"""The scores on the page and in the README are counted again here, straight from the recorded answers."""
import glob, json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
import evaluate, make_page


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


class Page(unittest.TestCase):
    def setUp(self):
        self.runs = [json.loads(read("results", os.path.basename(p))) for p in glob.glob(os.path.join(ROOT, "results", "*.json"))]
        self.questions = {q["q"]: q for q in json.loads(read("questions.json"))}
        self.assertTrue(self.runs)

    def test_page_and_readme_are_up_to_date(self):
        self.assertEqual(read("docs", "index.html"), make_page.page(make_page.results()))
        self.assertEqual(read("README.md"), make_page.fill(read("README.md"), make_page.results()))

    def test_every_question_was_asked_and_marked_right(self):
        for run in self.runs:
            self.assertEqual({a["q"] for a in run["answers"]}, set(self.questions))
            for a in run["answers"]:
                self.assertEqual(a["right"], bool(evaluate.mark(self.questions[a["q"]], {"found": bool(a["points"]), "points": a["points"]})), a["q"])

    def test_every_quote_is_really_in_the_documents(self):
        plain = lambda s: "".join(c for c in s.lower() if c.isalnum())
        for run in self.runs:
            for a in run["answers"]:
                for p in a["points"]:
                    self.assertIn(plain(p["quote"]), plain(read("samples", p["file"])), a["q"])

    def test_a_miss_is_never_a_made_up_answer(self):
        self.assertIn("It didn't make anything up in these runs", read("README.md"))
        for run in self.runs:
            for a in run["answers"]:
                self.assertTrue(a["right"] or not a["points"], a["q"])

    def test_the_example_question_worked_on_every_computer(self):
        example = "Can I use water to clean the plate?"
        for name in ("README.md", "GUIDE.md", "app.py"):
            self.assertIn(example, read(name))
        for run in self.runs:
            self.assertTrue([a for a in run["answers"] if a["q"] == example and a["right"]], run["model"])

    def test_the_story_of_the_test_matches_the_questions(self):
        questions, text = list(self.questions.values()), read("README.md")
        trick = [q for q in questions if q.get("none")]
        new = [q for q in questions if q.get("new")]
        old = [q for q in questions if not q.get("new")]
        old_trick = [q for q in old if q.get("none")]
        self.assertIn("%d, and %d of them were trick questions" % (len(questions), len(trick)), text)
        self.assertIn("%d, and %d of them were trick questions" % (len(old), len(old_trick)), text)
        self.assertIn("%d of %d right, %d of %d trick questions refused" % ((len(old) - len(old_trick),) * 2 + (len(old_trick),) * 2), text)
        self.assertIn("I added %d new questions" % len(new), text)

    def test_scores(self):
        for run in self.runs:
            for trick in (False, True):
                right = asked = 0
                for a in run["answers"]:
                    if bool(self.questions[a["q"]].get("none")) == trick:
                        asked += 1
                        right += a["right"]
                self.assertIn("%d of %d" % (right, asked), read("README.md"))


if __name__ == "__main__":
    unittest.main()
