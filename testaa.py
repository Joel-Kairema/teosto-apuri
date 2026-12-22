"""Ajaa testikysymykset läpi ja kirjoittaa tulokset tiedostoon tulokset.md.

    python testaa.py

Lue tulokset läpi ja arvioi itse: onko vastaus oikein, onko kieli oikea,
ohjautuvatko vaikeat tapaukset ihmiselle? Näin näet, missä apuri onnistuu ja
missä ei. Kymmenen kysymyksen ajo maksaa arviolta alle dollarin.
"""

from pathlib import Path

from apuri import Apuri, ApuriVirhe

KYSYMYKSET = Path(__file__).parent / "testikysymykset.txt"
TULOKSET = Path(__file__).parent / "tulokset.md"


def main() -> None:
    kysymykset = [r.strip() for r in KYSYMYKSET.read_text(encoding="utf-8").splitlines()
                  if r.strip() and not r.startswith("#")]
    apuri = Apuri()
    rivit = ["# Testiajon tulokset\n"]
    yhteensa = 0.0
    for n, kysymys in enumerate(kysymykset, start=1):
        print(f"[{n}/{len(kysymykset)}] {kysymys[:60]}…")
        rivit.append(f"## {n}. {kysymys}\n")
        try:
            t = apuri.kasittele(kysymys)
        except ApuriVirhe as virhe:
            rivit.append(f"Virhe: {virhe}\n")
            continue
        yhteensa += t.hinta_dollareina
        l = t.luonnos
        rivit.append(f"- Kieli: {t.analyysi.kieli}, aihe: {t.analyysi.aihe}, varmuus: {l.varmuus}")
        rivit.append(f"- Ihmiselle: {'KYLLÄ' if l.siirra_ihmiselle else 'ei'} ({l.perustelu})")
        if t.tarkistus:
            rivit.append(f"- Tarkistaja: {'hyväksytty' if t.tarkistus.hyvaksytty else 'huomautuksia'}")
        rivit.append("- Hakulauseet: " + ", ".join(t.analyysi.hakulauseet))
        rivit.append("- Lähteet: " + ", ".join(o.osio.url for o in t.kaytetyt_osumat))
        rivit.append("\n" + l.vastaus + "\n")
        if l.tarkistettavaa:
            rivit.append("Tarkistettavaa:\n" + "\n".join(f"- {k}" for k in l.tarkistettavaa) + "\n")
    rivit.append(f"\nKustannus yhteensä noin {yhteensa:.2f} $")
    TULOKSET.write_text("\n".join(rivit), encoding="utf-8")
    print(f"Valmis -> {TULOKSET} (noin {yhteensa:.2f} $)")


if __name__ == "__main__":
    main()
