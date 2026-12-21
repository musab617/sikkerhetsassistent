from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

epost = """
Fra: sikkerhet@nettbank-support.xyz
Emne: Kontoen din er sperret!
Hei, vi har oppdaget mistenkelig aktivitet. Logg inn innen 24 timer via
http://nettbank-verifiser.xyz/login, ellers blir kontoen din stengt.
"""

svar = client.beta.messages.create(
    model="claude-opus-5-6",
    max_tokens=2000,
    betas=["server-side-fallback-2026-07-01"],
    fallbacks="default",
    system="Du er en sikkerhetsekspert. Vurder om e-posten er phishing. "
           "Svar kort på norsk: risiko (lav/middels/høy) og 2-3 grunner.",
    messages=[{"role": "user", "content": epost}],
)

for blokk in svar.content:
    if blokk.type == "text":
        print(blokk.text)
        