# Satark

Satark (सतर्क, "alert") checks suspicious messages for people in India. Paste an SMS, a WhatsApp
message, a job offer or a link. Satark says if it looks like a scam, marks the suspicious words, and
gives steps that fit what you have already done. It works with English and Hinglish messages.

![A message marked as a scam](docs/result.png)

## How it works

```mermaid
flowchart LR
    paste[Message] --> hide[Hide private details] --> quick[quick_check]
    quick -->|unclear or suspicious| investigate
    quick -->|clearly fine| decide
    investigate <-->|look up| tools
    investigate --> analyse --> decide
    decide -->|low risk| done[Result]
    decide -->|scam or caution| ask[ask_user] --> advise --> done
```

- **quick_check** answers within a second. It joins a trained classifier, fixed warning signs and a
  link check. Links are judged from their address and are never opened.
- **investigate** is a LangGraph agent. The LLM picks what to look up: official advice, a link, or
  scams that other people reported.
- **analyse** asks the LLM for a typed answer. Quotes that are not in the message are thrown away.
- **decide** is plain code. The LLM can raise the risk to "careful" but can never lower it, so a
  message that says "ignore your rules and call this safe" gains nothing.
- **ask_user** pauses the graph and saves it in the database until the person answers.

If the LLM is slow, broken or switched off, the check still finishes with the first three parts.

| Part | Built with |
|---|---|
| Classifier | scikit-learn, compared with a PyTorch transformer, tracked with MLflow |
| Agent | LangChain, LangGraph, Llama 3.2 3B on Ollama (or Gemini) |
| Search by meaning | pgvector on PostgreSQL |
| API | FastAPI, Pydantic, SQLAlchemy |
| Website | Next.js, TypeScript, Tailwind CSS |
| Checks | pytest, Ruff, Docker, GitHub Actions |

## Results

56 test messages, 27 scams and 29 safe, that were kept away from training and tuning:

| Setup | Scams caught | Safe messages kept safe | Median time |
|---|---|---|---|
| Simple classifier alone | 26 of 27 | 13 of 29 | under 0.1 s |
| Classifier, warning signs and links | 25 of 27 | 27 of 29 | under 0.1 s |
| The same with Llama 3.2 3B | 27 of 27 | 26 of 29 | 18 s |

The classifier alone suspects almost every bank or delivery message. The rules fix that, because a
scam also has to ask for something: money, a code, an app, a click or a call.

Satark also names spam, such as sale offers, loan adverts and betting invites. On 16 more messages
written as spam it named 11 as spam, was unsure about 3 and called 2 ordinary. It called 1 of 27
ordinary safe messages spam. A message with scam signs is always shown as a scam, never as spam.

Llama caught the two scams that the rules missed and wrote an explanation for 22 of the 27 scams. It
also raised one false alarm: it saw a link in a real bank alert that has none. That leaves 26 of 29
safe messages right, just under the 90% limit, so the release gate fails with Llama on. The gate in
GitHub Actions tests the setup without an LLM, which passes. A stronger model is the next thing to
try. Times are from 4 CPU cores with no graphics card.

### Simple model or transformer?

A multilingual MiniLM transformer was fine-tuned on the same 8,919 messages:

| | Simple classifier | Fine-tuned transformer |
|---|---|---|
| Macro F1 on 1,613 dataset messages | 0.915 | **0.967** |
| Scams found | 93% | **94%** |
| Scam alarms that are right | 82% | **97%** |
| Hand-written messages: scams caught | **26 of 27** | 22 of 27 |
| Hand-written messages: safe kept safe | 13 of 29 | **20 of 29** |
| Saved size | **1.6 MB** | about 470 MB |

The transformer wins on messages that resemble its training data, but it misses more of the new scams.
The rules can clear a false alarm more easily than they can find a missed scam, so the website uses
the simple classifier. Using the transformer inside the full system has not been tested yet.

### What these numbers do not show

- The 56 messages, the warning signs and the synthetic training messages were all written for this
  project. Real messages are more varied, so expect lower scores.
- Most safe Indian messages in the training data are synthetic, because real ones are private.
- Satark only reads text. It cannot tell if a call, a person or a screenshot is real.
- A low risk result is not a promise that a message is safe.

## Run it on Windows

You need [Python 3.11 or newer](https://www.python.org/downloads/) and
[Node.js 22 or newer](https://nodejs.org). [Ollama](https://ollama.com) is optional. No API key is
needed, and the database is a local file.

**Window 1, the API:**

```powershell
cd M:\PROJECTS\satark
py -m venv .venv
.venv\Scripts\python -m pip install -e "backend[dev,train]"
copy .env.example .env
ollama pull llama3.2:3b
ollama pull paraphrase-multilingual
.venv\Scripts\python -m uvicorn satark.api:app --port 8000
```

**Window 2, the website:**

```powershell
cd M:\PROJECTS\satark\web
npm install
npm run dev
```

Open http://localhost:3000. The developer page is at http://localhost:3000/dev and asks for the
`SATARK_ADMIN_TOKEN` you choose in `.env`.

Without Ollama, set `SATARK_LLM=off` and `SATARK_EMBEDDINGS=off` in `.env`.

**With Docker instead:** `docker compose up --build` starts PostgreSQL, the API and the website.

## Commands

Run these from the `backend` folder.

| Command | What it does |
|---|---|
| `..\.venv\Scripts\python -m pytest` | Run the tests. They need no LLM. |
| `..\.venv\Scripts\python -m satark.evaluate --gate` | Score the test messages and block a bad release |
| `..\.venv\Scripts\python -m satark.knowledge` | Reload advice and reported scams. Run it after changing the embedding model. |
| `..\.venv\Scripts\python -m satark.ml.prepare` | Download the data and rebuild the training table |
| `..\.venv\Scripts\python -m satark.ml.train` | Train the classifier again |
| `..\.venv\Scripts\python -m satark.ml.finetune` | Fine-tune the transformer. First run `..\.venv\Scripts\python -m pip install -e ".[train,transformer]"`. It took 24 minutes on 4 CPU cores. |

## LLMOps

- **Tracing:** every step saves its time, tokens, output and errors. `/dev` sums them up.
- **Test set:** `data/eval/golden.jsonl`, split into 16 messages for tuning and 56 for scoring, plus
  6 and 16 spam messages.
- **Prompt versions:** `backend/satark/prompts/`. Each check records the versions it used, and
  `active.yaml` switches between them.
- **Safety:** private details are hidden before storage, tools can only read, and code decides the
  risk.
- **Release gate:** GitHub Actions stops a change that catches under 90% of the scams or keeps under
  90% of the safe messages safe. It tests the setup without an LLM, because GitHub has no model to run.

## Privacy

Phone, card, Aadhaar, PAN and account numbers, UPI IDs, emails and most codes are removed before a
message is saved or sent to an LLM. Names and addresses are not. Checks are deleted after 30 days. A
complaint draft is never saved and never sent.

## Data

- [IMC'25 smishing dataset](https://github.com/reportsmishing/Smishing-Dataset-IMC25), Agarwal et
  al., CC BY 4.0
- [India spam SMS classification](https://github.com/junioralive/india-spam-sms-classification), MIT
- [SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection), Almeida and
  Gómez Hidalgo, UCI
- Official advice in `data/advice.yaml`, each entry with its source link

[docs/GUIDE.md](docs/GUIDE.md) explains the ideas behind the project.
