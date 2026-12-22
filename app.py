import streamlit as st
from dotenv import load_dotenv
import anthropic
from sjekker import kjor_alle_sjekker

load_dotenv()
client = anthropic.Anthropic()

st.title("🛡️ Sikkerhetsassistent")
st.write("Lim inn en e-post, så vurderer vi om den er phishing.")

epost = st.text_area("E-posten:", height=250)

if st.button("Sjekk e-posten"):
    if not epost.strip():
        st.warning("Lim inn en e-post først.")
    else:
        funn = kjor_alle_sjekker(epost)

        st.subheader("🔍 Våre egne sjekker")
        if funn:
            for f in funn:
                st.write("⚠️ " + f)
        else:
            st.write("✅ Fant ingen kjente faresignaler.")

        st.subheader("🤖 AI-vurdering")
        with st.spinner("Analyserer..."):
            svar = client.beta.messages.create(
                model="claude-opus-5-6",
                max_tokens=2000,
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                system="Du er en sikkerhetsekspert. Vurder om e-posten er phishing. "
                       "Svar kort på norsk: risiko (lav/middels/høy) og 2-3 grunner.",
                messages=[{"role": "user", "content":
                           f"E-post:\n{epost}\n\nVåre automatiske sjekker fant:\n{funn}"}],
            )
        for blokk in svar.content:
            if blokk.type == "text":
                st.markdown(blokk.text)