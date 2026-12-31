# 🛡️ Svindelsjekk – AI Phishing Checker

[![Tests](https://github.com/musab617/sikkerhetsassistent/actions/workflows/tests.yml/badge.svg)](https://github.com/musab617/sikkerhetsassistent/actions/workflows/tests.yml)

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

## Tests and CI/CD

12 automated tests cover the phishing rules, the combined risk score and the masking of personal data. GitHub Actions runs them on every pull request, and Streamlit Cloud deploys new code from `main`.

The first run caught a real security bug. A link to `falskposten.no` was accepted as `posten.no`, because the check only compared the end of the domain. The link now has to match the sender's domain exactly or be a real subdomain of it.

![The failing test, then the fix](screenshots/ci-red-then-green.png)

A scheduled workflow also opens the live app every six hours. It wakes the app if Streamlit has put it to sleep, and fails if the app does not load.

```bash
pip install pytest
pytest
```

## Tech stack

Python · Streamlit · Anthropic Claude API · Regex · pytest · GitHub Actions · Streamlit Community Cloud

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
