import streamlit as st
from dotenv import load_dotenv
import anthropic
from sjekker import kjor_alle_sjekker, samlet_risiko, skjul_personopplysninger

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
            st.error("🔴 HØY RISIKO: Dette ligner phishing. Ikke klikk på noe!")
        elif risiko == "MIDDELS":
            st.warning("🟡 MIDDELS RISIKO: Vær forsiktig.")
        else:
            st.success("🟢 LAV RISIKO: Ser trygg ut.")

        st.subheader("🔍 Våre egne sjekker")
        if funn:
            for f in funn:
                st.write("⚠️ " + f)
        else:
            st.write("✅ Fant ingen kjente faresignaler.")

        st.subheader("🤖 AI-vurdering")
        st.markdown(ai_tekst)

        with st.expander("🔒 Dette ble sendt til AI-en (personopplysninger skjult)"):
            st.text(skjult)
            