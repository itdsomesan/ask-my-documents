# Ask my documents

You have a folder full of manuals and rules, and nobody remembers which file has the answer. Ask in your own words, and get the answer with the file it came from. If the files don't say, it tells you so.

### [▶ See real answers](https://itdsomesan.github.io/ask-my-documents/)

Nothing to install. It works on a phone too.

[![The page with a question, the answer and the file it came from](screenshots/answers.png)](https://itdsomesan.github.io/ask-my-documents/)

> **Real or made up?** The program works and the answers are real, recorded as they came. The three example documents are made up.

> **Where it stands:** Ready to try with the lighter model, checked on Windows, Linux and Mac. The bigger model is still being tested.

## The problem

The answer is in a document somewhere, but finding it takes longer than asking a colleague. An online AI can read the files for you, but then they leave your computer, and it can make things up.

## How it works

### 1. Choose a folder

Word, PDF or text files. They stay on your computer.

![Choosing the folder and the model](screenshots/choose.png)

### 2. Ask a question

It finds the right parts of your files, and a model on your own computer writes the answer.

### 3. Check where it came from

Every answer shows the file and the exact words. If the words aren't really in the file, or a number doesn't match, the answer is thrown away before you see it.

![An answer with its source](screenshots/ask.png)

## Use it with your own files

**What you need:** a computer with at least 8 GB of memory and 8 GB of free disk space. No account, and no cost.

1. Install [Python](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download). Both are free. On Windows, tick "Add python.exe to PATH" when you install Python. Open Ollama once.
2. On this page, press the green **Code** button, then **Download ZIP**, and unpack it.
3. Start it:
   - **Windows:** double-click `start-windows.bat`
   - **Mac and Linux:** open Terminal, type `bash ` with a space after it, drag the file `start-mac-linux.command` into the window and press Enter
4. A page opens in your browser. Press **Read my documents** to try the examples first. The first time, it downloads the models, so give it a few minutes.

Windows may ask if you trust the file, because it came from the internet. It's ten short lines, and you can open it in Notepad to read it first.

## Does it get the answers right?

I asked the same questions on different computers. Trick questions have no answer in the documents, so the right reply is "I can't find this".

<!-- scores -->
| Computer | Model | Questions right | Trick questions refused | Usual wait |
|---|---|---|---|---|
| Linux | qwen3:4b | 15 of 17 | 10 of 10 | 24 seconds |
| Mac | qwen3:4b | 16 of 17 | 10 of 10 | 25 seconds |
| Windows | qwen3:4b | 14 of 17 | 10 of 10 | 38 seconds |
<!-- end of scores -->

Every time it missed one, it said "I can't find this". It didn't make anything up in these runs. The same model gives slightly different answers on different computers.

The bigger model, qwen3:8b, isn't in the table yet. It did well in an earlier, shorter test on a real laptop, and the longer test is still running.

These are ordinary computers without a graphics card, so they're slow. The documents are short and easy, so expect a lower score with your own. For anything that matters, open the file and check.

## How it was tested

Only with the three made-up documents in this project.

| | Earlier test | Latest test |
|---|---|---|
| Computer | A laptop with a small graphics card | GitHub's temporary Windows, Linux and Mac computers, no graphics card |
| Model | The bigger one, qwen3:8b | The lighter one, qwen3:4b |
| Questions | 18, and 7 of them were trick questions | 27, and 10 of them were trick questions |
| Result | 11 of 11 right, 7 of 7 trick questions refused | In the table above |

In the latest test, each computer started empty, installed everything and answered every question once. I added 9 new questions, and [every answer](results) is saved here.

Don't compare the two directly. The earlier one was shorter, and I had already fixed two mistakes using some of its questions.

**Not tested yet:** long or complicated documents, and many files at once.

## Check it yourself

Open [the answers](https://itdsomesan.github.io/ask-my-documents/). The three documents are at the bottom of that page.

1. **How long does the oil on the WP-50 need to warm up?** Find it in `widget-press-large-manual.md`: 4 minutes
2. **What does fault E3 mean on the WP-50?** It says "I can't find this". Only the other machine's manual explains E3

Every score in the first table is counted a second time, straight from the [recorded answers](results), by a [separate test](tests/test_page.py).

## What I learned

- **Two similar manuals fool it.** Asked about one machine, it answered from the manual of another, with a perfect quote. Now it checks which machine the page is about.
- **Don't ask the AI to check itself.** It agrees with itself. Simple code checks every quote and every number.
- **Test with questions that have no answer.** Without them, you never see it make things up.
- **A small computer can run out of memory.** The first version said the wrong program was missing. Now it says what happened and what to do.

## Words used here

| Word | Meaning |
|---|---|
| Model | The AI that writes the answer. Here it runs on your own computer |
| Ollama | A free program that runs models on your computer |
| Quote | The exact words from your file |
| RAG | The technical name for this: look it up first, then answer |

<details>
<summary><b>For developers</b></summary>

### Built with

| Part | Tools |
|---|---|
| Search | SQLite full text search and bge-m3 vectors, joined |
| Answers | qwen3:4b, or the bigger qwen3:8b, with Ollama |
| Page | Python's own web server, only open to this computer |
| PDF | pypdf, the only package |

### Run it

```bash
git clone https://github.com/itdsomesan/ask-my-documents.git
cd ask-my-documents
python3 app.py                       # the page
python3 rag.py index                 # or without the page
python3 rag.py ask "Can I use water to clean the plate?"
python3 -m unittest discover tests   # no models needed
python3 evaluate.py                  # every question, with the models
python3 make_page.py                 # rebuild the page and the table from results/
```

On Windows, type `python` instead of `python3`. For PDF files, `pip install pypdf`; the start files do this for you.

[GUIDE.md](GUIDE.md) explains how it's built, step by step, with the mistakes to avoid.

### Settings

| Variable | Default | Meaning |
|---|---|---|
| `DOCS` | `samples` | Your folder |
| `DATA` | `data` | Where the index is kept |
| `OLLAMA` | `http://127.0.0.1:11434` | Address of Ollama |
| `CHAT` | `qwen3:4b` | Model that answers |
| `EMBED` | `bge-m3` | Model that compares meaning |
| `MIN_SCORE` | `0.42` | Below this, it says "I can't find this" |

### Folders

- `samples/` the made-up documents
- `results/` the recorded answers, one file for each computer
- `docs/` the page for visitors
- `tests/` the program, the page and the scores

### Known limits

- For one person on one computer. No sign-in.
- It doesn't read scans, photos or spreadsheets, and in Word files it skips headers, footers and text boxes.
- Each question stands alone. It doesn't remember the last one.
- A real quote can still be misunderstood by the model.

</details>
