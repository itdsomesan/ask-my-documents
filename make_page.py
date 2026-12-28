"""Builds docs/index.html, the page for visitors, and the score table in the README, from the recorded answers in results/. Nothing is typed in.

    python3 make_page.py        on Windows: python make_page.py
"""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = ("workshop-rules.md", "widget-press-manual.md", "widget-press-large-manual.md")


def results():
    """Every recorded run, the better model first."""
    folder = os.path.join(HERE, "results")
    runs = []
    for name in sorted(os.listdir(folder)):
        if name.endswith(".json"):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                runs.append(dict(json.load(f), computer=name.split("-")[0].capitalize()))
    return sorted(runs, key=lambda r: (r["model"] != "qwen3:8b", r["computer"]))


def score(run, trick=None, new=None):
    """(right, asked) for all questions, or only the trick ones, or only the new ones."""
    asked = [a for a in run["answers"] if trick in (None, a["trick"]) and new in (None, a["new"])]
    return sum(a["right"] for a in asked), len(asked)


def middle(run):
    """The middle waiting time in seconds: half the answers were faster, half slower."""
    times = sorted(a["seconds"] for a in run["answers"])
    return times[len(times) // 2]


def table(runs):
    rows = ["| Computer | Model | Questions right | Trick questions refused | Usual wait |", "|---|---|---|---|---|"]
    for run in runs:
        rows.append("| %s | %s | %d of %d | %d of %d | %d seconds |" % ((run["computer"], run["model"]) + score(run, trick=False) + score(run, trick=True) + (middle(run),)))
    return "\n".join(rows)


def fill(text, runs):
    """The README with the score table between its two marks."""
    start, end = "<!-- scores -->\n", "\n<!-- end of scores -->"
    return text[:text.index(start) + len(start)] + table(runs) + text[text.index(end):]


def day(text):
    """2026-12-28 becomes 28 December 2026."""
    year, month, number = text.split("-")
    return "%d %s %s" % (int(number), "January February March April May June July August September October November December".split()[int(month) - 1], year)


def page(runs):
    e, best = html.escape, runs[0]
    items = []
    for a in best["answers"]:
        body = "".join("<div class=point><p>%s</p><small>%s, %s: “%s”</small></div>" % (e(p["text"]), e(p["file"]), e(p["place"]), e(p["quote"])) for p in a["points"])
        body = body or "<p class=none>I can't find this in the documents.</p>"
        mark = "" if a["right"] else "<p class=wrong>Our test marked this one as wrong. It stays here so you can see it.</p>"
        tag = "<span>trick question</span>" if a["trick"] else ""
        items.append("<details><summary>%s %s</summary>%s%s</details>" % (e(a["q"]), tag, body, mark))
    papers = []
    for name in SAMPLES:
        with open(os.path.join(HERE, "samples", name), encoding="utf-8") as f:
            papers.append("<details><summary>%s</summary><pre>%s</pre></details>" % (e(name), e(f.read().strip())))
    right, asked = score(best)
    return TEMPLATE % {"n": asked, "right": right, "model": e(best["model"]), "date": day(best["date"]), "items": "\n".join(items), "papers": "\n".join(papers)}


TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ask my documents</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#07131a;color:#e8eef1;font:17px/1.5 system-ui,sans-serif}main{max-width:760px;margin:auto;padding:32px 20px 60px}
h1{font-size:28px;margin:0 0 4px}h2{font-size:20px;margin:32px 0 4px}p{margin:0 0 14px;color:#b4c4cc}a{color:#8fd6d6}
details{background:#0c1d26;border:1px solid #1d3540;border-radius:10px;margin:10px 0;padding:0 16px}summary{padding:13px 0;cursor:pointer}summary:focus-visible{outline:3px solid #ffb454}
summary span{font-size:13px;color:#ffb454;border:1px solid #ffb454;border-radius:99px;padding:1px 8px;white-space:nowrap}
.point{border-left:3px solid #8fd6d6;padding:2px 0 2px 14px;margin:4px 0 16px}.point p,.none{margin:0;color:#e8eef1}.point small{color:#b4c4cc}.none{padding-bottom:14px}.wrong{color:#ffb454}
pre{white-space:pre-wrap;font:15px/1.5 system-ui,sans-serif;color:#b4c4cc;margin:0 0 16px}
</style></head><body><main>
<h1>Ask my documents</h1>
<p>Ask a question about your own files. Every answer shows where it comes from, and if the files don't say, it tells you so. <a href="https://github.com/itdsomesan/ask-my-documents">See the whole project</a></p>
<p>This page shows real answers, recorded on %(date)s with the model %(model)s. The documents are made up. To ask your own questions, run it on your computer. This is the small version of <a href="https://github.com/itdsomesan/ask-my-documents#the-full-version-i-built">a bigger system</a>.</p>
<h2>Tap a question</h2>
<p>%(right)d of the %(n)d were right. The trick questions have no answer in the documents, so the right reply is "I can't find this".</p>
%(items)s
<h2>Check the answers yourself</h2>
<p>These are the three documents it read.</p>
%(papers)s
</main></body></html>
"""


def main():
    runs = results()
    if not runs:
        sys.exit("There are no recorded answers in results/ yet.")
    with open(os.path.join(HERE, "docs", "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page(runs))
    path = os.path.join(HERE, "README.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(fill(text, runs))
    print(table(runs))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
