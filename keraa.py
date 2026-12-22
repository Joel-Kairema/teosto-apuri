"""Vaihe 1: kerää Teoston julkiset ohjesivut ja pilkkoo ne osioiksi.

Ajetaan kerran (ja uudelleen, kun haluaa päivittää tiedot):

    python keraa.py

Tulos tallentuu tiedostoon data/osiot.jsonl. Jokainen rivi on yksi osio
(yksi väliotsikko ja sen alla oleva teksti) sekä tieto, miltä sivulta se tuli.
"""

import json
import time
from collections import deque
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

SIVUSTO = "https://www.teosto.fi"

# Mistä haku aloitetaan ja minkä osoitteiden alle se saa edetä.
ALOITUSSIVUT = [
    f"{SIVUSTO}/musiikintekijalle/",
    f"{SIVUSTO}/usein-kysyttya/",
    f"{SIVUSTO}/tilityskalenteri/",
]
SALLITUT_POLUT = ("/musiikintekijalle/", "/usein-kysyttya/", "/tilityskalenteri/")

MAKS_SIVUT = 200          # Yläraja, ettei haku karkaa käsistä.
VIIVE_SEKUNTEINA = 1.0    # Kohtelias tauko pyyntöjen välillä.
MAKS_OSION_PITUUS = 2500  # Merkkiä. Pidemmät osiot pilkotaan kappaleittain.
MIN_OSION_PITUUS = 120    # Tätä lyhyemmät osiot yhdistetään seuraavaan.
USER_AGENT = "teosto-apuri-prototyyppi/0.1 (opiskeluprojekti)"

TULOSTIEDOSTO = Path(__file__).parent / "data" / "osiot.jsonl"
OTSIKKOMERKKI = "\u0000OTSIKKO\u0000"


def normalisoi(url: str) -> str:
    """Poistaa #-ankkurin ja ?-parametrit, jotta sama sivu ei tule kahdesti."""
    url, _ = urldefrag(url)
    osat = urlparse(url)
    polku = osat.path if osat.path.endswith("/") else osat.path + "/"
    return f"{osat.scheme}://{osat.netloc}{polku}"


def kuuluu_hakuun(url: str) -> bool:
    osat = urlparse(url)
    if osat.netloc != urlparse(SIVUSTO).netloc:
        return False
    if any(osat.path.lower().endswith(p) for p in (".pdf", ".jpg", ".png", ".docx", ".xlsx")):
        return False
    return osat.path.startswith(SALLITUT_POLUT)


def pura_sisalto(html: str) -> tuple[str, BeautifulSoup]:
    """Palauttaa sivun otsikon ja pääsisällön ilman valikoita, ylä- ja alatunnistetta."""
    soup = BeautifulSoup(html, "html.parser")
    otsikko = soup.find("h1")
    sivun_nimi = otsikko.get_text(" ", strip=True) if otsikko else (soup.title.string or "").strip()

    sisalto = soup.find("main") or soup.find("article") or soup.body or soup
    for turha in sisalto.find_all(["nav", "header", "footer", "script", "style", "noscript", "form", "aside", "svg", "iframe"]):
        turha.decompose()
    return sivun_nimi, sisalto


def pilko_osioiksi(sivun_nimi: str, sisalto, url: str) -> list[dict]:
    """Jakaa sivun osioihin väliotsikoiden (h2, h3) kohdalta."""
    for h in sisalto.find_all(["h2", "h3"]):
        ankkuri = h.get("id") or ""
        h.replace_with(f"\n{OTSIKKOMERKKI}{ankkuri}|{h.get_text(' ', strip=True)}\n")

    teksti = sisalto.get_text("\n")
    rivit = [r.strip() for r in teksti.splitlines()]
    teksti = "\n".join(r for r in rivit if r)

    osiot = []
    palat = teksti.split(OTSIKKOMERKKI)
    # Ensimmäinen pala on ennen ensimmäistä väliotsikkoa (johdanto).
    raaka = [("", sivun_nimi, palat[0])]
    for pala in palat[1:]:
        otsikkorivi, _, runko = pala.partition("\n")
        ankkuri, _, otsikko = otsikkorivi.partition("|")
        raaka.append((ankkuri, otsikko, runko))

    # Liian lyhyt osio liitetään seuraavan osion alkuun.
    yhdistetyt = []
    edelta = ""
    for ankkuri, otsikko, runko in raaka:
        runko = f"{edelta}\n\n{runko}".strip() if edelta else runko.strip()
        edelta = ""
        if len(runko) < MIN_OSION_PITUUS:
            edelta = f"{otsikko}\n{runko}".strip() if otsikko != sivun_nimi else runko
            continue
        yhdistetyt.append((ankkuri, otsikko, runko))
    if edelta:
        if yhdistetyt:
            a, o, r = yhdistetyt[-1]
            yhdistetyt[-1] = (a, o, f"{r}\n\n{edelta}")
        else:
            yhdistetyt.append(("", sivun_nimi, edelta))

    # Pilkotaan liian pitkät osiot kappaleittain.
    for ankkuri, otsikko, runko in yhdistetyt:
        for osa in pilko_pitka(runko):
            osiot.append({
                "url": f"{url}#{ankkuri}" if ankkuri else url,
                "sivu": sivun_nimi,
                "otsikko": otsikko or sivun_nimi,
                "teksti": osa,
            })
    return osiot


def pilko_pitka(teksti: str) -> list[str]:
    """Pilkkoo pitkän tekstin kappaleiden ja tarvittaessa virkkeiden kohdalta."""
    if len(teksti) <= MAKS_OSION_PITUUS:
        return [teksti]
    palat = []
    for kappale in teksti.split("\n"):
        if len(kappale) <= MAKS_OSION_PITUUS:
            palat.append(kappale)
        else:
            palat.extend(v + "." for v in kappale.split(". ") if v)
    osat, nykyinen = [], ""
    for pala in palat:
        if nykyinen and len(nykyinen) + len(pala) > MAKS_OSION_PITUUS:
            osat.append(nykyinen.strip())
            nykyinen = ""
        nykyinen += pala + "\n"
    if nykyinen.strip():
        osat.append(nykyinen.strip())
    return osat


def keraa() -> None:
    robots = RobotFileParser(f"{SIVUSTO}/robots.txt")
    try:
        robots.read()
    except Exception:
        print("robots.txt-tiedostoa ei saatu luettua, jatketaan varovasti.")

    istunto = requests.Session()
    istunto.headers["User-Agent"] = USER_AGENT

    jono = deque(normalisoi(u) for u in ALOITUSSIVUT)
    nahdyt = set(jono)
    kaikki_osiot = []
    sivuja = 0

    while jono and sivuja < MAKS_SIVUT:
        url = jono.popleft()
        if robots.mtime() and not robots.can_fetch(USER_AGENT, url):
            print(f"  ohitetaan (robots.txt): {url}")
            continue
        try:
            vastaus = istunto.get(url, timeout=20)
        except requests.RequestException as virhe:
            print(f"  virhe: {url}: {virhe}")
            continue
        if vastaus.status_code != 200 or "text/html" not in vastaus.headers.get("Content-Type", ""):
            continue

        sivuja += 1
        # Linkit kerätään ennen kuin sisältöä siivotaan.
        linkit = BeautifulSoup(vastaus.text, "html.parser").find_all("a", href=True)
        for a in linkit:
            uusi = normalisoi(urljoin(url, a["href"]))
            if uusi not in nahdyt and kuuluu_hakuun(uusi):
                nahdyt.add(uusi)
                jono.append(uusi)

        sivun_nimi, sisalto = pura_sisalto(vastaus.text)
        osiot = pilko_osioiksi(sivun_nimi, sisalto, url)
        kaikki_osiot.extend(osiot)
        print(f"[{sivuja}] {sivun_nimi} ({len(osiot)} osiota)")
        time.sleep(VIIVE_SEKUNTEINA)

    TULOSTIEDOSTO.parent.mkdir(exist_ok=True)
    with TULOSTIEDOSTO.open("w", encoding="utf-8") as f:
        for i, osio in enumerate(kaikki_osiot):
            osio["id"] = i
            f.write(json.dumps(osio, ensure_ascii=False) + "\n")
    print(f"\nValmis: {sivuja} sivua, {len(kaikki_osiot)} osiota -> {TULOSTIEDOSTO}")


if __name__ == "__main__":
    keraa()
