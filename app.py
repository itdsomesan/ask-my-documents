"""Ask my documents, in a page in your browser. Only this computer can open it.

    python3 app.py        on Windows: python app.py
"""
import json
import os
import sys
import threading
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import rag

PORT = int(os.environ.get("PORT", "8765"))
MODELS = {"qwen3:4b": "Lighter. For a computer with 8 GB of memory", "qwen3:8b": "Bigger, still being tested. For 16 GB of memory or more"}
CHOICE = os.path.join(rag.DATA, "choice.json")
work, state = threading.Lock(), {"busy": "", "error": "", "done": ""}


def remember():
    os.makedirs(rag.DATA, exist_ok=True)
    with open(CHOICE, "w", encoding="utf-8") as f:
        json.dump({"folder": rag.DOCS, "model": rag.CHAT}, f)


def recall():
    try:
        with open(CHOICE, encoding="utf-8") as f:
            saved = json.load(f)
        rag.DOCS, rag.CHAT = saved["folder"], saved["model"]
    except (OSError, ValueError, KeyError):
        pass


def models():
    """The models on this computer, or None when Ollama isn't running."""
    try:
        with urllib.request.urlopen(rag.OLLAMA + "/api/tags", timeout=3) as reply:
            return [m["name"].replace(":latest", "") for m in json.load(reply)["models"]]
    except (OSError, ValueError):
        return None


def pull(name):
    request = urllib.request.Request(rag.OLLAMA + "/api/pull", json.dumps({"model": name}).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as reply:
        for line in reply:
            step = json.loads(line)
            if step.get("error"):
                raise rag.Problem("The download stopped: " + step["error"])
            if step.get("total"):
                state["busy"] = "Downloading %s: %d%%" % (name, 100 * step.get("completed", 0) / step["total"])


def prepare(folder, model):
    """Download what is missing, then read the documents."""
    try:
        have = models()
        if have is None:
            raise rag.Problem("Ollama isn't running. Install it from ollama.com, open it, and try again.")
        for name in (rag.EMBED, model):
            if name not in have:
                state["busy"] = "Downloading %s" % name
                pull(name)
        state["busy"] = "Reading your documents"
        rag.DOCS, rag.CHAT = folder, model
        count = rag.index()
        remember()
        state["done"] = "Ready. %d passages read from %s." % (count, folder) + "".join("\nLeft out: %s: %s" % s for s in rag.SKIPPED)
    except rag.Problem as problem:
        state["error"] = str(problem)
    except OSError:
        state["error"] = "The download stopped. Check the internet and press the button again: it carries on where it was."
    finally:
        state["busy"] = ""
        work.release()


class Page(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, kind="application/json", code=200):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def mine(self):
        """Only this page may use it, not another website open in the same browser."""
        names = ("127.0.0.1:%d" % self.server.server_port, "localhost:%d" % self.server.server_port)
        return self.headers.get("Host") in names and self.headers.get("Origin", "http://" + names[0]) in ["http://" + n for n in names]

    def do_GET(self):
        if not self.mine():
            return self.send({"error": "Not allowed"}, code=403)
        if self.path == "/":
            return self.send(HTML, "text/html")
        if self.path == "/state":
            have = models()
            ready = have is not None and rag.CHAT in have and os.path.exists(os.path.join(rag.DATA, "index.db"))
            return self.send(dict(state, ollama=have is not None, have=have or [], ready=ready, folder=rag.DOCS, model=rag.CHAT, models=MODELS))
        self.send({"error": "Not found"}, code=404)

    def do_POST(self):
        if not self.mine() or self.headers.get("Content-Type") != "application/json":
            return self.send({"error": "Not allowed"}, code=403)
        try:
            asked = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 20000)))
        except ValueError:
            return self.send({"error": "That didn't arrive properly. Try again."}, code=400)
        if self.path == "/prepare":
            folder, model = os.path.expanduser(str(asked.get("folder", "")).strip().strip("\"'")), asked.get("model")
            if not os.path.isdir(folder):
                return self.send({"error": "I can't find that folder. Copy its full path from your file window."})
            if model not in MODELS:
                return self.send({"error": "Pick one of the two models."})
            if not work.acquire(blocking=False):
                return self.send({"error": "Still busy with the last one."})
            state.update(busy="Starting", error="", done="")
            threading.Thread(target=prepare, args=(folder, model), daemon=True).start()
            return self.send({})
        if self.path == "/ask":
            question = str(asked.get("question", "")).strip()[:1000]
            if not question:
                return self.send({"error": "Type a question first."})
            if not work.acquire(blocking=False):
                return self.send({"error": "Still busy with the last one."})
            try:
                return self.send(rag.ask(question))
            except rag.Problem as problem:
                return self.send({"error": str(problem)})
            finally:
                work.release()
        self.send({"error": "Not found"}, code=404)


HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ask my documents</title><style>
*{box-sizing:border-box}body{margin:0;background:#07131a;color:#e8eef1;font:17px/1.5 system-ui,sans-serif}main{max-width:760px;margin:auto;padding:32px 20px 60px}
h1{font-size:28px;margin:0 0 4px}h2{font-size:18px;margin:0 0 6px}p{margin:0 0 14px;color:#b4c4cc}section{background:#0c1d26;border:1px solid #1d3540;border-radius:12px;padding:20px;margin-top:18px}
label{display:block;margin:12px 0 4px}input,select,textarea{width:100%;padding:12px;border-radius:8px;border:1px solid #35596a;background:#07131a;color:#e8eef1;font:inherit}
button{margin-top:14px;padding:12px 20px;border:0;border-radius:8px;background:#8fd6d6;color:#07131a;font:inherit;font-weight:600;cursor:pointer}button:disabled{opacity:.5}
:focus-visible{outline:3px solid #ffb454;outline-offset:2px}.say{white-space:pre-line;margin:12px 0 0}.bad{color:#ffb454}.point{border-left:3px solid #8fd6d6;padding:2px 0 2px 14px;margin:16px 0}
.point p{margin:0;color:#e8eef1}.point small{color:#b4c4cc}a{color:#8fd6d6}</style></head><body><main>
<h1>Ask my documents</h1><p>Every answer shows where it comes from. Your documents stay on this computer.</p>
<section><h2>1. Choose your documents</h2><p>A folder with Word, PDF or text files. The example folder is filled in, so you can try it first.</p>
<form id=f><label for=folder>Folder</label><input id=folder><label for=model>Which model answers</label><select id=model></select>
<p class=say>The first time, it downloads the models. That is about 4 GB for the lighter one, or 6.5 GB for the bigger one.</p><button id=read>Read my documents</button><p id=s1 class=say role=status></p></form></section>
<section><h2>2. Ask</h2><form id=a><label for=q>Your question</label><textarea id=q rows=2 placeholder="Can I use water to clean the plate?"></textarea><button id=go disabled>Ask</button></form>
<div id=out role=status></div></section></main><script>
const $=i=>document.getElementById(i);let first=true,asking=false;
const say=(e,t,bad)=>{e.textContent=t;e.classList.toggle('bad',!!bad)};
const post=async(u,b)=>(await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).json();
async function look(){let s;try{s=await(await fetch('/state')).json()}catch{say($('s1'),'The program was closed. Start it again, then reload this page.',1);$('go').disabled=true;return setTimeout(look,3000)}
if(first){$('folder').value=s.folder;for(const[m,t]of Object.entries(s.models))$('model').add(new Option(t+' ('+m+')',m,false,m===s.model));first=false}
$('read').disabled=!!s.busy;$('go').disabled=!s.ready||!!s.busy||asking;
if(!s.ollama)say($('s1'),'Ollama isn\\'t running. It is the free program that runs the models. Install it from ollama.com, open it, and this page carries on by itself.',1);
else if(s.busy)say($('s1'),s.busy+'...');else if(s.error)say($('s1'),s.error,1);else say($('s1'),s.done||(s.ready?'Ready. You can ask now.':'Press the button to start.'));
setTimeout(look,s.busy?1000:3000)}
$('f').onsubmit=async e=>{e.preventDefault();$('read').disabled=true;const r=await post('/prepare',{folder:$('folder').value,model:$('model').value});if(r.error){say($('s1'),r.error,1);$('read').disabled=false}else say($('s1'),'Starting...')};
$('a').onsubmit=async e=>{e.preventDefault();const o=$('out');asking=true;$('go').disabled=true;o.replaceChildren();const w=document.createElement('p');w.className='say';w.textContent='Looking. On a computer without a strong graphics card this can take a minute or two.';o.append(w);
let r;try{r=await post('/ask',{question:$('q').value})}catch{r={error:'The program stopped answering. Start it again.'}}asking=false;$('go').disabled=false;o.replaceChildren();
if(r.error||!r.found){const p=document.createElement('p');p.className='say'+(r.error?' bad':'');p.textContent=r.error||"I can't find this in the documents.";return o.append(p)}
for(const x of r.points){const d=document.createElement('div');d.className='point';const p=document.createElement('p');p.textContent=x.text;const s=document.createElement('small');s.textContent=x.file+', '+x.place+': \\u201c'+x.quote+'\\u201d';d.append(p,s);o.append(d)}};
look()</script></body></html>"""


def main():
    recall()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Page)
    except OSError:
        sys.exit("Something already uses port %d. Is it open already? Look at http://127.0.0.1:%d" % (PORT, PORT))
    address = "http://127.0.0.1:%d" % PORT
    print("Open %s in your browser. Close this window to stop." % address)
    if not os.environ.get("NO_BROWSER"):
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
