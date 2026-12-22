# 🛡️ Svindelsjekk – AI Phishing Checker

**Live demo:** https://svindelsjekk.streamlit.app

Paste a suspicious email and get a risk rating in seconds. Svindelsjekk combines
my own rule-based security checks with an AI assessment (Claude API), and it
**masks personal data before anything is sent to the AI**.

The app is in Norwegian, made for Norwegian users and common Norwegian scams
(fake Posten, bank and BankID messages).

![Front page](screenshots/forside.png)
![Result](screenshots/resultat.png)

## Features

- **Rule-based checks** (`sjekker.py`), written from scratch with regex:
  - insecure `http://` links and links to IP addresses
  - domains often used in phishing (`.top`, `.xyz`, `.click`, …)
  - sender domain that doesn't match the link domain
  - urgency words ("innen 24 timer", "sperret", "BankID", …)
- **AI assessment** with Claude, which returns LOW / MEDIUM / HIGH and short reasons
- **Combined risk score**: the higher of the rule score and the AI score, so
  the AI can't "talk down" a clear red flag
- **Privacy by design (GDPR)**: account numbers, Norwegian national ID numbers
  (fødselsnummer), phone numbers and email names are replaced with
  `[PLACEHOLDERS]` before the text leaves the app. Users can see exactly what was sent.
- Nothing is stored.

## How it works

```
Email text ──► Rule checks ─────────────┐
     │                                  ├──► Combined risk ──► Result
     └──► Mask personal data ──► Claude ┘
```

## Tech stack

Python · Streamlit · Anthropic Claude API · Regex · Streamlit Community Cloud

## Run it locally

```bash
git clone https://github.com/musab617/sikkerhetsassistent.git
cd sikkerhetsassistent
pip install -r requirements.txt
```

Create a `.env` file with your key (never commit this file):

```
ANTHROPIC_API_KEY=your-key-here
```

Then run:

```bash
streamlit run app.py
```

## Security notes

- The API key lives in `.env` locally (git-ignored) and in Streamlit Secrets in production.
- A spending limit is set on the API account to prevent abuse.

## Known limitations

- First names inside free text are not masked (only structured data is).
- The rules are tuned for common Norwegian scams; new tricks may slip past them.
- The result is an assessment, not a guarantee.

## Roadmap

- Log explainer tab: paste a security log and get it explained in plain language
- English / Norwegian language toggle

---

Made by **Musab Ahmed**, cybersecurity student.
