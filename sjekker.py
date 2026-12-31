import re

HASTEORD = ["haster", "umiddelbart", "innen 24 timer", "sperret", "stengt",
            "bekreft", "verifiser", "passord", "bankid", "urgent", "suspended"]

RISIKO_DOMENER = (".xyz", ".top", ".click", ".zip", ".ru")


def finn_lenker(tekst):
    return re.findall(r"https?://[^\s<>\"',]+", tekst)


def finn_avsender_domene(tekst):
    treff = re.search(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", tekst)
    return treff.group(1).lower() if treff else None


def sjekk_lenker(tekst):
    funn = []
    for lenke in finn_lenker(tekst):
        domene = lenke.split("/")[2].lower()
        if lenke.startswith("http://"):
            funn.append(f"Usikker lenke (ikke https): {lenke}")
        if re.fullmatch(r"[\d.]+(:\d+)?", domene):
            funn.append(f"Lenken går til en IP-adresse: {lenke}")
        if domene.endswith(RISIKO_DOMENER):
            funn.append(f"Lenken bruker et domene som ofte misbrukes: {domene}")
    return funn


def sjekk_avsender(tekst):
    avsender = finn_avsender_domene(tekst)
    if not avsender:
        return []
    funn = []
    for lenke in finn_lenker(tekst):
        domene = lenke.split("/")[2].lower()
        if domene != avsender and not domene.endswith("." + avsender):
            funn.append(f"Avsender ({avsender}) og lenke ({domene}) har ulike domener")
    return funn


def sjekk_hasteord(tekst):
    liten = tekst.lower()
    return [f"Presser deg til å handle raskt: «{o}»" for o in HASTEORD if o in liten]


def kjor_alle_sjekker(tekst):
    return sjekk_lenker(tekst) + sjekk_avsender(tekst) + sjekk_hasteord(tekst)




NIVAER = ["LAV", "MIDDELS", "HØY"]


def regel_risiko(funn):
    if len(funn) >= 3:
        return "HØY"
    if len(funn) >= 1:
        return "MIDDELS"
    return "LAV"


def les_ai_risiko(ai_tekst):
    forste_linje = ai_tekst.strip().split("\n")[0].upper()
    for nivaa in ["HØY", "MIDDELS", "LAV"]:
        if nivaa in forste_linje:
            return nivaa
    return "MIDDELS"


def samlet_risiko(funn, ai_tekst):
    return max(regel_risiko(funn), les_ai_risiko(ai_tekst), key=NIVAER.index)



def skjul_personopplysninger(tekst):
    tekst = re.sub(r"\b\d{4}[.\s]\d{2}[.\s]\d{5}\b", "[KONTONUMMER]", tekst)
    tekst = re.sub(r"\b\d{6}\s?\d{5}\b", "[FØDSELSNUMMER]", tekst)
    tekst = re.sub(r"(?:\+47\s?)?\b(?:\d\s?){7}\d\b", "[TELEFON]", tekst)
    tekst = re.sub(r"[\w.+-]+@", "[NAVN]@", tekst)
    return tekst
