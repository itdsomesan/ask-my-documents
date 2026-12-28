"""The page and the file reading, without Ollama."""
import http.client, json, os, re, shutil, socket, sys, tempfile, threading, time, unittest, urllib.error, zipfile
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import app, rag

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


class App(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.docs = os.path.join(self.tmp, "my docs é")
        os.mkdir(self.docs)
        self.was = rag.post, rag.DATA, rag.DOCS, rag.CHAT, app.models, app.CHOICE
        rag.DATA = os.path.join(self.tmp, "data")
        app.CHOICE = os.path.join(rag.DATA, "choice.json")
        rag.post = lambda path, body: {"embeddings": [[1.0, 0.5] for _ in body["input"]]} if path == "/api/embed" else {"message": {"content": json.dumps(
            {"found": True, "points": [{"text": "Bake for 40 minutes.", "quote": "Bake the rye bread for 40 minutes", "extract": 1}]})}}
        app.models = lambda: ["bge-m3", "qwen3:8b", "qwen3:4b"]
        self.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Page)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        rag.post, rag.DATA, rag.DOCS, rag.CHAT, app.models, app.CHOICE = self.was
        shutil.rmtree(self.tmp, ignore_errors=True)

    def word(self, name, *paragraphs):
        body = "".join('<w:p>%s<w:r><w:t>%s</w:t></w:r></w:p>' % ('<w:pPr><w:pStyle w:val="Heading1"/></w:pPr>' if h else "", t) for h, t in paragraphs)
        with zipfile.ZipFile(os.path.join(self.docs, name), "w") as z:
            z.writestr("word/document.xml", "<w:document %s><w:body>%s</w:body></w:document>" % (W, body))

    def call(self, path, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)
        c.request("POST" if body is not None else "GET", path, json.dumps(body) if body is not None else None, dict({"Content-Type": "application/json"}, **headers))
        r = c.getresponse()
        text = r.read().decode()
        c.close()
        return r.status, text

    def read_folder(self):
        self.assertEqual(json.loads(self.call("/prepare", {"folder": self.docs, "model": "qwen3:4b"})[1]), {})
        for _ in range(100):
            s = json.loads(self.call("/state")[1])
            if not s["busy"]:
                return s
            time.sleep(0.05)
        self.fail("still busy")

    def test_word_file_from_start_to_answer(self):
        self.word("bread.docx", (True, "Rye bread"), (False, "Bake the rye bread for 40 minutes, then let it cool."))
        with open(os.path.join(self.docs, "broken.docx"), "w") as f:
            f.write("not a Word file")
        s = self.read_folder()
        self.assertTrue(s["ready"], s)
        self.assertIn("Left out: broken.docx", s["done"])
        answer = json.loads(self.call("/ask", {"question": "How long do I bake rye bread?"})[1])
        self.assertEqual((answer["points"][0]["file"], answer["points"][0]["place"]), ("bread.docx", "Rye bread"))

    def test_problems_are_said_in_plain_words(self):
        self.assertIn("can't find that folder", self.call("/prepare", {"folder": "/nowhere/at/all", "model": "qwen3:4b"})[1])
        self.assertIn("No text found", self.read_folder()["error"])
        self.assertIn("Type a question", self.call("/ask", {"question": " "})[1])
        app.models = lambda: None
        self.assertIn("Ollama isn't running", self.read_folder()["error"])

    def test_ollama_closed(self):
        rag.post, was = self.was[0], rag.OLLAMA
        rag.OLLAMA = "http://127.0.0.1:9"
        try:
            with self.assertRaises(rag.Problem) as caught:
                rag.embed(["x"])
            self.assertIn("Ollama isn't running", str(caught.exception))
        finally:
            rag.OLLAMA = was

    def test_ollama_stops_in_the_middle(self):
        rag.post, was = self.was[0], rag.OLLAMA
        door = socket.create_server(("127.0.0.1", 0))

        def hang_up():
            line = door.accept()[0]
            line.recv(65536)
            line.close()
        threading.Thread(target=hang_up, daemon=True).start()
        rag.OLLAMA = "http://127.0.0.1:%d" % door.getsockname()[1]
        try:
            with self.assertRaises(rag.Problem) as caught:
                rag.embed(["x"])
            self.assertIn("too big for this computer's memory", str(caught.exception))
        finally:
            rag.OLLAMA = was
            door.close()

    def test_every_kind_of_failure_gets_the_right_advice(self):
        rag.post = self.was[0]
        stopped, off, slow = "too big for this computer's memory", "Ollama isn't running", "more than 15 minutes"
        cases = [(ConnectionResetError(), stopped), (ConnectionAbortedError(), stopped), (BrokenPipeError(), stopped),
                 (ConnectionRefusedError(), off), (TimeoutError(), slow)]
        for error, advice in cases:
            for raised in (error, urllib.error.URLError(error)):
                with self.subTest(error=repr(raised)), mock.patch("urllib.request.urlopen", side_effect=raised):
                    with self.assertRaises(rag.Problem) as caught:
                        rag.embed(["x"])
                    self.assertIn(advice, str(caught.exception))

    def test_other_websites_are_refused(self):
        self.assertEqual(self.call("/state", Host="evil.example")[0], 403)
        self.assertEqual(self.call("/ask", {"question": "x"}, Origin="https://evil.example")[0], 403)
        self.assertEqual(self.call("/ask", {"question": "x"}, **{"Content-Type": "text/plain"})[0], 403)

    def test_only_this_computer_can_open_it(self):
        with mock.patch("app.ThreadingHTTPServer") as server, mock.patch.dict(os.environ, NO_BROWSER="1"), mock.patch("builtins.print"):
            app.main()
        self.assertEqual(server.call_args[0][0][0], "127.0.0.1")

    def test_the_only_address_it_calls_is_ollama_on_this_computer(self):
        self.assertTrue(os.environ.get("OLLAMA") or rag.OLLAMA == "http://127.0.0.1:11434")
        calls = 0
        for module in (app, rag):
            with open(module.__file__, encoding="utf-8") as f:
                text = f.read()
            for start in re.findall(r"urllib\.request\.(?:Request|urlopen)\(([\w.]+)", text):
                self.assertIn(start, ("OLLAMA", "rag.OLLAMA", "request"))
                calls += 1
            self.assertNotRegex(text, r"\b(requests|socket|smtplib|ftplib|subprocess)\b(?=[.,\n])")
        self.assertGreaterEqual(calls, 4)

    def test_it_never_changes_your_documents(self):
        self.word("note.docx", (False, "Bake the rye bread for 40 minutes, then let it cool."))
        path = os.path.join(self.docs, "note.docx")
        with open(path, "rb") as f:
            before = f.read()
        self.read_folder()
        with open(path, "rb") as f:
            self.assertEqual(f.read(), before)
        self.assertEqual(os.listdir(self.docs), ["note.docx"])

    def test_pdf(self):
        try:
            import pypdf
        except ImportError:
            self.skipTest("needs pypdf")
        text = b"BT /F1 12 Tf 40 700 Td (Bake the rye bread for 40 minutes, then let it cool.) Tj ET"
        parts = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
                 b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 800]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
                 b"<</Length %d>>stream\n%s\nendstream" % (len(text), text), b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
        out, at = b"%PDF-1.4\n", []
        for n, p in enumerate(parts, 1):
            at.append(len(out))
            out += b"%d 0 obj%s endobj\n" % (n, p)
        start = len(out)
        out += b"xref\n0 6\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % a for a in at) + b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % start
        with open(os.path.join(self.docs, "bread.pdf"), "wb") as f:
            f.write(out)
        self.assertTrue(self.read_folder()["ready"])
        self.assertEqual(rag.search("rye bread")[1][0]["place"], "page 1")


if __name__ == "__main__":
    unittest.main()
