# The full version I built

The project you can download here is the small version. This page explains the big one: a laptop that looks after the documents of someone who works with manuals and rules every day.

It isn't here to download, because it was made for one person and works with private documents. There are no names, addresses or real files on this page. The grey boxes in the pictures cover private details.

## Who does what

| Who | Job |
|---|---|
| **The user** | Asks questions, adds files, checks documents, asks for new features. Has no access to the setup |
| **Bob, the assistant** | An AI in the user's chat page. Answers from the files and does office work |
| **Tom, the IT agent** | A second AI, running on Hermes Agent. Looks after the laptop, answers tickets and builds new features |
| **Me** | I approve, test and have the last word, in Tom's Telegram chat on my phone |

![A request goes from Bob to Tom, then to me for approval, then back to Tom](screenshots/full-version/how-a-request-works.png)

## Why the user has no access to the setup

It's for safety. The user only gets the page: chat, files, documents and the to-do list. They can't open the server, the settings, the automations or the passwords. So the system can't be changed or opened to the internet by mistake, and someone who gets hold of the user's password still can't reach the system.

If the user needs something technical, they ask in the chat, and it goes like this:

| Step | Who |
|---|---|
| Asks for it in the chat | The user |
| Opens a ticket | The assistant |
| Checks it and says what it would do | Tom |
| **Approves it, or says not now** | **Me, with a button in Tom's Telegram chat** |
| Builds or changes it | Tom |
| Tests it and says it works | Me |
| Tells the user | The assistant |

Nobody can skip my step. The user can't approve, the assistant can't, and Tom can't approve his own work. The only thing Tom does without asking is look after what I already approved, such as repairing a tool, with no extra rights.

The two AIs have different rights too. The assistant can't touch the system, and Tom can't read everything the user has.

## What the user sees

One page in the browser, on a computer or a phone:

- **Chat.** Several chats at once, all saved. Answers show the file and the page they came from. If the files don't say, it can look online, and says so.
- **Files.** Add, find, rename and move files. Word, Excel and PowerPoint open and save in the page.
- **Documents made for them.** The assistant fills in templates and makes Word, Excel and PowerPoint files and pictures. They wait in a "For review" folder.
- **To-do list and reminders.** The user and the assistant share them.
- **News.** A message on the page when a ticket is finished or the system needs a restart.

![The chat page, with the folders on the left and a to-do request](screenshots/full-version/chat.png)

## How a file gets in

1. The user drops a file in the inbox.
2. A script notices it and reads it: text, scans, photos, video and voice.
3. The user or the assistant says which folder it belongs to.
4. It's cut into short passages and added to the search, by words and by meaning.
5. From then on, the assistant can answer from it.

## How a ticket works

Something is broken, or the user has an idea. They just say so in the chat.

```mermaid
flowchart TD
    A[User asks in the chat] --> B[Assistant opens a ticket]
    B --> C[Tom checks it and writes what he would do]
    C --> D{I press Approve in Telegram}
    D -->|Not now| E[User is told]
    D -->|Approve| F[Tom builds it and tests it on made-up files]
    F --> G{I test it}
    G -->|Not right| F
    G -->|It works| H[Ticket closes and the user is told]
```

- Every ticket has a number and a history. The assistant can always say where it stands.
- Tom looks for new tickets every 15 minutes. The AI only wakes up when there is something to do, which saves money.
- If Tom is down, the ticket still reaches me.
- Fixing a tool I already approved doesn't need a new yes, as long as it gets no extra rights.

![The list of finished tickets](screenshots/full-version/tickets.png)

## How a new feature is built

1. Tom writes a small program in a locked box: no internet, no passwords, and only a copy of the file it needs.
2. It tests it on made-up files.
3. I approve that exact version. If one line changes, it needs a new yes.
4. The assistant gets the new tool, and the user can ask for it in the chat.

One example is a tool that takes pictures out of documents and puts them in a Word file.

## What Tom does by himself

- Answers me in Telegram: what's open, how the laptop is doing, when the last backup was
- Checks the system every week, and prepares updates for me to approve
- Starts again by itself after a restart
- Keeps the documentation up to date when something changes
- Builds small apps, such as a page with numbers: tickets, use, cost and accuracy
- Shares notes with the assistant, so I'm not the one passing messages. A note never counts as a yes

## What comes next

**The user's own Telegram.** Today the user gets news on the page, and only I use Telegram. The next step is the user's own Telegram chat with the assistant, with a message when a document is ready to review or a ticket is finished. This is built and tested with a stand-in, but not connected yet.

## How it's kept safe

- **Two sign-ins from outside:** one at Cloudflare, then another on the page. After three wrong tries it locks and tells me.
| First sign-in, at Cloudflare | Second sign-in, on the page |
|---|---|
| ![Cloudflare asks for an email and sends a code](screenshots/full-version/first-sign-in.png) | ![The page asks for a password](screenshots/full-version/second-sign-in.png) |

- **The most private folder** needs its own password.
- **Approvals only count from me.** The buttons are handled by a plain script, not by an AI, so no AI can press them.
- **New tools run in a locked box** without internet.
- **Some things never go online.** The assistant uses an online model, and the owner of the documents agreed. Photos, videos, spreadsheets and emails aren't sent, and names and phone numbers are hidden where the scripts spot them. That catches a lot, not everything.
- **Deleted isn't gone.** Files and chats move to an archive first.
- **A daily spending limit on pictures,** and a record of what every online answer costs, without its text.
- **Backups every night,** also to a second machine.

## Everything it's built with

The CasaOS home screen, with a tile for each app:

![CasaOS with Hermes, n8n, Ollama, Approvals, Documentation and Insights](screenshots/full-version/home-screen.png)

Bob in n8n. Each circle is something it can do:

![The assistant in n8n with its tools](screenshots/full-version/assistant-in-n8n.png)

| Part | Tools |
|---|---|
| The computer | A laptop with a small graphics card, Ubuntu |
| Apps in separate boxes | Docker, with CasaOS as the home screen |
| Way in from outside | Cloudflare Tunnel and Cloudflare Access |
| Doors between the apps | Caddy |
| The user's page, tickets, approvals, backups | My own Python scripts |
| The assistant | n8n, with an online Claude model through OpenRouter |
| Tom, the IT agent | Hermes Agent, in Telegram |
| Local AI | Ollama: Qwen3 for writing, Qwen2.5-VL for photos, Llama 3.2 for small jobs |
| Search in the files | bge-m3 and SQLite |
| Reading files | PyMuPDF for PDFs, openpyxl for spreadsheets, Tesseract for scans, Whisper for voice and video |
| Editing in the browser | Collabora Online |
| Search on the internet | SearXNG |
| Pictures | A Microsoft image model, through OpenRouter |
| Help with building it | Claude Code |

## What I learned

- **Two agents with clear jobs work better than one that does everything.** Mixing them up caused most of the confusion in the first days.
- **An approval has to be a real button.** An AI can misread "yes" in a chat.
- **Tell the AI what is really going on.** Tom once told me a feature wasn't built, when he had already built it. Now he gets the real list of tickets with every message.
- **Test accuracy with questions that have no answer.** That is where an AI makes things up.
