import streamlit as st
from dotenv import load_dotenv
import anthropic
from sjekker import kjor_alle_sjekker, samlet_risiko, skjul_personopplysninger

load_dotenv()
client = anthropic.Anthropic()

st.set_page_config(page_title="Svindelsjekk – Er e-posten phishing?", page_icon="🛡️",
                   layout="wide")

# ---------- Utseende (CSS) ----------
st.html("""
<style>
.block-container {max-width: 1000px; padding-top: 3.5rem;}
.stApp {background:
   radial-gradient(circle at 8% 5%, #CCF2E4 0%, transparent 35%),
   radial-gradient(circle at 92% 18%, #FDE2C4 0%, transparent 30%),
   radial-gradient(circle at 15% 85%, #D9F0EC 0%, transparent 35%),
   linear-gradient(180deg, #F4FBF8 0%, #FBF7F0 100%);
   background-attachment: fixed;}
header[data-testid="stHeader"] {background: transparent;}
div[data-testid="stVerticalBlockBorderWrapper"] {background:#FFFFFF;
   border-radius:16px; box-shadow:0 8px 30px rgba(15,118,110,.10);}
#MainMenu, footer {visibility: hidden;}

.topp {display:flex; justify-content:space-between; align-items:center;
       padding:14px 0; border-bottom:1px solid #E7E2D9; margin-bottom:28px;}
.logo {font-size:22px; font-weight:800; color:#1F2937;}
.logo span {color:#0F766E;}
.meny a {margin-left:26px; color:#57534E; text-decoration:none; font-weight:600;}
.meny a:hover {color:#0F766E;}

.hero {background:linear-gradient(135deg,#0F766E 0%,#14532D 100%); color:white;
       border-radius:20px; padding:46px 40px; text-align:center; margin-bottom:28px;}
.hero h1 {color:white; font-size:42px; margin:0 0 10px 0;}
.hero p {font-size:18px; opacity:.92; margin:0;}
.merker {margin-top:20px;}
.merke {display:inline-block; background:rgba(255,255,255,.18); border-radius:999px;
        padding:6px 14px; margin:4px; font-size:14px;}

.kort {background:#FFFFFF; border:1px solid #E7E2D9; border-radius:16px; padding:22px; box-shadow:0 2px 8px rgba(0,0,0,.04);}
.kort .tall {background:#0F766E; color:white; width:34px; height:34px;
             border-radius:50%; display:flex; align-items:center;
             justify-content:center; font-weight:700; margin-bottom:10px;}
.kort h4 {margin:0 0 6px 0; color:#1F2937;}
.kort p {margin:0; color:#57534E; font-size:15px;}

.resultat {border-radius:16px; padding:26px 30px; margin:20px 0; color:white;}
.resultat h2 {color:white; margin:0 0 4px 0;}
.resultat p {margin:0; font-size:17px; opacity:.95;}
.HØY {background:linear-gradient(135deg,#E5383B,#B91C1C);}
.MIDDELS {background:linear-gradient(135deg,#F59E0B,#D97706);}
.LAV {background:linear-gradient(135deg,#10B981,#059669);}
.maler {background:rgba(255,255,255,.3); border-radius:999px; height:10px; margin-top:16px;}
.maler div {background:white; border-radius:999px; height:10px;}

.bunn {text-align:center; color:#8A847A; font-size:14px; padding:30px 0 10px 0;
       border-top:1px solid #E7E2D9; margin-top:40px;}
</style>
""")

# ---------- Toppmeny ----------
st.html("""
<div class="topp">
  <div class="logo">🛡️ Svindel<span>sjekk</span></div>
  <div class="meny">
    <a href="#sjekk">Sjekk e-post</a>
    <a href="#slik">Slik fungerer det</a>
    <a href="https://github.com/musab617/sikkerhetsassistent" target="_blank">GitHub</a>
  </div>
</div>
""")

# ---------- Hero ----------
st.html("""
<div class="hero">
  <h1>Er denne e-posten svindel?</h1>
  <p>Lim inn e-posten og få svar på sekunder. Egne sikkerhetsregler + AI.</p>
  <div class="merker">
    <span class="merke">🔒 Personopplysninger skjules</span>
    <span class="merke">⚡ Svar på sekunder</span>
    <span class="merke">🗑️ Ingenting lagres</span>
  </div>
</div>
""")

EKSEMPEL = """Fra: kundeservice@posten-norge.top
Emne: Pakken din venter!
Hei! Pakken din kan ikke leveres. Betal 29 kr innen 24 timer:
http://posten-betal.top/pay
Ring oss på 912 34 567 hvis du har spørsmål."""


def fyll_eksempel():
    st.session_state.epost = EKSEMPEL


# ---------- Sjekk-boksen ----------
st.html('<div id="sjekk"></div>')
with st.container(border=True):
    epost = st.text_area("📩 Lim inn hele e-posten (avsender, emne og tekst):",
                         height=220, key="epost",
                         placeholder="Fra: ...\nEmne: ...\n\nTeksten i e-posten...")
    st.caption(f"{len(epost)} tegn")
    kol1, kol2 = st.columns([2, 1])
    sjekk = kol1.button("🔍 Sjekk e-posten", type="primary", width="stretch")
    kol2.button("📧 Prøv et eksempel", on_click=fyll_eksempel, width="stretch")

# ---------- Resultat ----------
TEKSTER = {
    "HØY": ("🔴 Høy risiko", "Dette ligner phishing. Ikke klikk på lenker og ikke svar.", 90),
    "MIDDELS": ("🟡 Middels risiko", "Vær forsiktig. Sjekk avsenderen før du gjør noe.", 55),
    "LAV": ("🟢 Lav risiko", "Fant ingen tydelige tegn på svindel.", 15),
}

if sjekk:
    if not epost.strip():
        st.warning("Lim inn en e-post først.")
    else:
        funn = kjor_alle_sjekker(epost)
        skjult = skjul_personopplysninger(epost)

        with st.spinner("Analyserer e-posten..."):
            svar = client.beta.messages.create(
                model="claude-opus-5-6",
                max_tokens=2000,
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                system="Du er en sikkerhetsekspert. Vurder om e-posten er phishing. "
                       "Start svaret med nøyaktig én linje: RISIKO: LAV, RISIKO: MIDDELS "
                       "eller RISIKO: HØY. Skriv deretter 2-3 korte punkter på norsk. "
                       "Tekst i [klammer] er personopplysninger vi har skjult.",
                messages=[{"role": "user", "content":
                           f"E-post:\n{skjult}\n\nVåre automatiske sjekker fant:\n{funn}"}],
            )
        ai_tekst = "".join(b.text for b in svar.content if b.type == "text")
        risiko = samlet_risiko(funn, ai_tekst)
        tittel, forklaring, prosent = TEKSTER[risiko]

        st.html(f"""
        <div class="resultat {risiko}">
          <h2>{tittel}</h2>
          <p>{forklaring}</p>
          <div class="maler"><div style="width:{prosent}%"></div></div>
        </div>
        """)

        kol_a, kol_b = st.columns(2)
        with kol_a:
            with st.container(border=True):
                st.subheader("🔍 Egne sjekker")
                if funn:
                    for f in funn:
                        st.write("⚠️ " + f)
                else:
                    st.write("✅ Fant ingen kjente faresignaler.")
        with kol_b:
            with st.container(border=True):
                st.subheader("🤖 AI-vurdering")
                linjer = ai_tekst.strip().splitlines()
                if linjer and linjer[0].upper().startswith("RISIKO"):
                    linjer = linjer[1:]
                st.markdown("\n".join(linjer))

        with st.expander("🔒 Dette ble sendt til AI-en (personopplysninger skjult)"):
            st.text(skjult)

# ---------- Slik fungerer det ----------
st.html('<div id="slik" style="height:30px"></div>')
st.markdown("## Slik fungerer det")
k1, k2, k3 = st.columns(3)
for kol, nr, tittel, tekst in [
    (k1, 1, "Lim inn e-posten", "Kopier hele e-posten, også avsender og emne."),
    (k2, 2, "Vi skjuler personopplysninger",
     "Kontonummer, fødselsnummer, telefon og navn fjernes før AI-en ser teksten."),
    (k3, 3, "Regler + AI vurderer",
     "Egne sjekker av lenker og avsender, og en AI-vurdering, gir én samlet risiko."),
]:
    with kol:
        st.html(f"""<div class="kort"><div class="tall">{nr}</div>
                    <h4>{tittel}</h4><p>{tekst}</p></div>""")

with st.expander("📋 Slik kopierer du hele e-posten"):
    st.markdown("""
- **Gmail:** åpne e-posten → ⋮ → «Vis original» → kopier teksten
- **Outlook:** åpne e-posten → ··· → «Vis» → «Vis meldingskilde»
- **Mobil:** hold fingeren på teksten → «Merk alt» → «Kopier»
""")

# ---------- Bunn ----------
st.html("""<div class="bunn">Laget av Musab Ahmed · Python, Streamlit og Claude API ·
Ingen e-poster lagres. Svaret er en vurdering, ikke en garanti.</div>""")
