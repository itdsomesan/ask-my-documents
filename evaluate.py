"""Ask every question in questions.json and mark the answers. Includes trick questions that the documents do not answer.

A question counts as right when every word in "must" is in the answer and the right file is the source.
A trick question ("none") counts as right when nothing is answered."""
import json, re, sys, time
import rag


def mark(question, answer):
    if question.get("none"):
        return not answer["found"]
    said = " ".join(p["text"] + " " + p["quote"] for p in answer["points"]).lower()
    words = set(re.findall(r"\w+", said))
    return answer["found"] and all(w.lower() in words for w in question["must"]) and question["file"] in [p["file"] for p in answer["points"]]


def main(path="questions.json", save=None):
    with open(path, encoding="utf-8") as f:
        questions = json.load(f)
    right = {False: 0, True: 0}
    total = {False: 0, True: 0}
    kept = []
    for question in questions:
        trick = bool(question.get("none"))
        start = time.time()
        answer = rag.ask(question["q"])
        good = mark(question, answer)
        kept.append({"q": question["q"], "trick": trick, "new": bool(question.get("new")), "right": good, "seconds": round(time.time() - start), "points": answer["points"]})
        if save:     # after every question, so a stopped run keeps what it has
            with open(save, "w", encoding="utf-8") as f:
                json.dump({"model": rag.CHAT, "date": time.strftime("%Y-%m-%d"), "answers": kept}, f, indent=1, ensure_ascii=False)
        total[trick] += 1
        right[trick] += good
        print("right" if good else "WRONG", "|", question["q"], flush=True)
    print("\nAnswered correctly: %d of %d. Trick questions refused: %d of %d." % (right[False], total[False], right[True], total[True]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main(*sys.argv[1:3])
    except rag.Problem as problem:
        sys.exit(str(problem))
