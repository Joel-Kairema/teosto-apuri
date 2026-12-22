"""Käyttöliittymä. Käynnistys: streamlit run app.py"""

import anthropic
import streamlit as st

from apuri import Apuri, ApuriVirhe
from haku import Hakemisto

ESIMERKIT = {
    "Valitse esimerkki…": "",
    "Yhteisbiisin osuudet (suomi)": (
        "Moi! Tein kaverin kanssa biisin, hän teki sävellyksen ja minä sanat. "
        "Miten jaamme osuudet teosilmoituksessa ja pitääkö meidän molempien tehdä ilmoitus?"
    ),
    "Milloin rahat tulevat (suomi)": (
        "Soitin viime kesänä kymmenen keikkaa ja tein esitysilmoitukset. "
        "Milloin saan niistä korvaukset?"
    ),
    "Ersättning från utlandet (ruotsi)": (
        "Hej! Min låt har spelats på radio i Tyskland. Hur får jag ersättning för det, "
        "och behöver jag göra något själv?"
    ),
    "Joining as a new songwriter (englanti)": (
        "Hi, I'm a songwriter living in Helsinki and I just released my first single on Spotify. "
        "Should I join Teosto, and what does it cost?"
    ),
    "Puuttuva tilitys (vaatii ihmisen)": (
        "Kesäkuun tilityksestäni puuttuu kokonaan radiosoitot, vaikka kappaleeni soi Radio Suomessa "
        "useita kertoja. Mistä tämä johtuu?"
    ),
}

st.set_page_config(page_title="Palveluneuvojan apuri", page_icon="🎵", layout="wide")
st.title("Palveluneuvojan apuri")
st.caption(
    "Prototyyppi, joka luonnostelee vastauksia musiikintekijöiden kysymyksiin Teoston julkisten "
    "ohjesivujen perusteella. Ei Teoston virallinen työkalu. Neuvoja tarkistaa ja lähettää vastauksen aina itse."
)


@st.cache_resource
def lataa_apuri() -> Apuri:
    return Apuri(Hakemisto())


try:
    apuri = lataa_apuri()
except FileNotFoundError as virhe:
    st.error(str(virhe))
    st.stop()

with st.sidebar:
    st.subheader("Esimerkkiviestit")
    valinta = st.selectbox("Esimerkki", list(ESIMERKIT), label_visibility="collapsed")
    st.divider()
    st.write(f"Tietopohjassa {len(apuri.hakemisto.osiot)} osiota Teoston ohjesivuilta.")
    osioita = st.slider("Haettavien osioiden määrä", 3, 15, 8)

viesti = st.text_area("Asiakkaan viesti", value=ESIMERKIT[valinta], height=150)

if st.button("Luo vastausluonnos", type="primary"):
    try:
        with st.spinner("Analysoin viestiä, haen ohjeita, kirjoitan luonnoksen ja tarkistan sen…"):
            tulos = apuri.kasittele(viesti, osioita=osioita)
    except ApuriVirhe as virhe:
        st.warning(str(virhe))
        st.stop()
    except anthropic.AuthenticationError:
        st.error("API-avain puuttuu tai on virheellinen. Katso README:n ohjeet.")
        st.stop()
    except anthropic.RateLimitError:
        st.error("Liikaa pyyntöjä. Odota hetki ja yritä uudelleen.")
        st.stop()
    except anthropic.APIConnectionError:
        st.error("Yhteys Clauden rajapintaan ei toimi. Tarkista verkkoyhteys.")
        st.stop()
    except anthropic.APIStatusError as virhe:
        st.error(f"Rajapinnan virhe ({virhe.status_code}): {virhe.message}")
        st.stop()
    # Tulos talteen, jotta se säilyy, kun luonnosta muokataan (Streamlit ajaa sivun uudelleen).
    st.session_state["tulos"] = tulos

if "tulos" in st.session_state:
    tulos = st.session_state["tulos"]
    a, l = tulos.analyysi, tulos.luonnos
    sarakkeet = st.columns(4)
    sarakkeet[0].metric("Kieli", a.kieli)
    sarakkeet[1].metric("Aihe", a.aihe)
    sarakkeet[2].metric("Varmuus", l.varmuus)
    sarakkeet[3].metric("Kustannus", f"{tulos.hinta_dollareina:.3f} $")

    if l.siirra_ihmiselle:
        st.error(f"Vaatii neuvojan käsittelyä: {l.perustelu}")
    else:
        st.success(f"Luonnos valmis tarkistettavaksi. {l.perustelu}")

    vasen, oikea = st.columns([3, 2])
    with vasen:
        st.subheader("Vastausluonnos")
        st.text_area("Muokattava luonnos", value=l.vastaus, height=350, label_visibility="collapsed")
    with oikea:
        st.subheader("Tarkista ennen lähettämistä")
        for kohta in l.tarkistettavaa or ["Ei erityisiä tarkistettavia kohtia."]:
            st.markdown(f"- {kohta}")
        st.subheader("Lähteet")
        if tulos.kaytetyt_osumat:
            for o in tulos.kaytetyt_osumat:
                st.markdown(f"- [{o.osio.sivu}: {o.osio.otsikko}]({o.osio.url})")
        else:
            st.write("Luonnos ei perustu mihinkään lähteeseen.")

    with st.expander("Näin apuri päätyi tähän"):
        st.markdown(f"**Tiivistelmä:** {a.tiivistelma}")
        st.markdown(f"**Vaatii asiakkaan omia tietoja:** {'kyllä' if a.vaatii_asiakastiedot else 'ei'}")
        st.markdown("**Hakulauseet:** " + ", ".join(f"`{h}`" for h in a.hakulauseet))
        st.markdown("**Löydetyt osiot:**")
        for i, o in enumerate(tulos.osumat, start=1):
            st.markdown(f"{i}. [{o.osio.sivu}: {o.osio.otsikko}]({o.osio.url}), pisteet {o.pisteet:.2f}")
        if tulos.tarkistus:
            tila = "hyväksytty" if tulos.tarkistus.hyvaksytty else "huomautuksia"
            st.markdown(f"**Tarkistaja:** {tila}")
            for v in tulos.tarkistus.tukemattomat_vaitteet:
                st.markdown(f"- Ei lähteissä: {v}")
        st.caption(f"Tokenit: {tulos.tokenit_sisaan} sisään, {tulos.tokenit_ulos} ulos.")
