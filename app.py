import streamlit as st
from dotenv import load_dotenv
import anthropic
from sjekker import kjor_alle_sjekker, samlet_risiko, skjul_personopplysninger

load_dotenv()
client = anthropic.Anthropic()

st.set_page_config(page_title="Sikkerhetsassistent", page_icon="🛡️")

EKSEMPEL = """Fra: kundeservice@posten-norge.top
Emne: Pakken din venter!
Hei! Pakken din kan ikke leveres. Betal 29 kr innen 24 timer:
http://posten-betal.top/pay
Ring oss på 912 34 567 hvis du har spørsmål."""


def fyll_eksempel():
    st.session_state.epost = EKSEMPEL


st.title("🛡️ Sikkerhetsassistent")
st.markdown("#### Er denne e-posten svindel? Få svar på sekunder.")
st.caption("Kombinerer egne sikkerhetsregler med AI. Personopplysninger skjules før analysen.")

epost = st.text_area("Lim inn e-posten her:", height=220, key="epost",
                     placeholder="Fra: ...\nEmne: ...\n\nTeksten i e-posten...")

kol1, kol2 = st.columns(2)
sjekk = kol1.button("🔍 Sjekk e-posten", type="primary", width="stretch")
kol2.button("📧 Prøv et eksempel", on_click=fyll_eksempel, width="stretch")

if sjekk:
    if not epost.strip():
        st.warning("Lim inn en e-post først.")
    else:
        funn = kjor_alle_sjekker(epost)
        skjult = skjul_personopplysninger(epost)

        with st.spinner("Analyserer..."):
            svar = client.beta.messages.create(
                model="claude-opus-5-6",
                max_tokens=2000,
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                system="Du er en sikkerhetsekspert. Vurder om e-posten er phishing. "
                       "Start svaret med nøyaktig én linje: RISIKO: LAV, RISIKO: MIDDELS "
                       "eller RISIKO: HØY. Skriv deretter 2-3 korte grunner på norsk. "
                       "Tekst i [klammer] er personopplysninger vi har skjult.",
                messages=[{"role": "user", "content":
                           f"E-post:\n{skjult}\n\nVåre automatiske sjekker fant:\n{funn}"}],
            )
        ai_tekst = "".join(b.text for b in svar.content if b.type == "text")

        risiko = samlet_risiko(funn, ai_tekst)
        if risiko == "HØY":
            st.error("### 🔴 HØY RISIKO\nDette ligner phishing. Ikke klikk på lenker eller svar.")
        elif risiko == "MIDDELS":
            st.warning("### 🟡 MIDDELS RISIKO\nVær forsiktig og sjekk avsenderen.")
        else:
            st.success("### 🟢 LAV RISIKO\nFant ingen tydelige tegn på svindel.")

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
                st.markdown(ai_tekst)

        with st.expander("🔒 Dette ble sendt til AI-en (personopplysninger skjult)"):
            st.text(skjult)

st.divider()
st.caption("Laget av Musab Ahmed · Python, Streamlit og Claude API · Ingen e-poster lagres.")
