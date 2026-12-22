# Palveluneuvojan apuri

Prototyyppi, joka luonnostelee vastauksia musiikintekijöiden ja kustantajien kysymyksiin
Teoston julkisten ohjesivujen perusteella. Neuvoja tarkistaa luonnoksen ja lähettää sen itse.

![Apuri](kuvakaappaus.png)

*Henkilökohtainen harjoitusprojekti, ei Teoston virallinen työkalu.*

## Miten se toimii

1. Claude lukee asiakkaan viestin, tunnistaa kielen ja aiheen ja muotoilee hakusanat.
2. Hakusanoilla etsitään sopivimmat kohdat noin 120 ohjesivulta.
3. Claude kirjoittaa luonnoksen asiakkaan kielellä (suomi, ruotsi tai englanti) vain
   löydettyjen lähteiden pohjalta.
4. Erillinen tarkistusvaihe vertaa luonnosta lähteisiin ja merkitsee väitteet, joita
   lähteet eivät tue.

Neuvoja näkee luonnoksen, lähdelinkit ja listan tarkistettavista kohdista. Kysymykset,
jotka vaativat asiakkaan omia tietoja (esim. puuttuva tilitys), ohjataan ihmiselle.

## Valinnat

- **Lähteet ensin.** Malli ei saa vastata muistinsa varassa eikä keksiä summia tai
  päivämääriä. Jos lähteet eivät riitä, se sanoo sen.
- **Vaiheet erikseen.** Analyysi, haku, kirjoitus ja tarkistus ovat omia vaiheitaan,
  joten jokaista voi testata ja parantaa erikseen.
- **Säännöt omassa tiedostossaan.** Vastausten tyyli ja säännöt ovat tiedostossa
  [`SKILL.md`](skills/teosto-asiakasvastaus/SKILL.md), jota voi muokata ilman ohjelmointia.
- **Ihminen päättää.** Apuri ei lähetä mitään itse.

## Rajoitukset

- Apuri näkee vain julkiset sivut, ei asiakkaan omia tietoja.
- Haku perustuu sanojen samankaltaisuuteen, joten hyvin eri sanoin esitetty kysymys voi
  jäädä löytymättä.
- Yksi luonnos maksaa noin 5–8 senttiä.

## Ajaminen

Vaatii Python 3.11+ ja Anthropic API -avaimen.

```
pip install -r requirements.txt
python keraa.py        # kerää ohjesivut
streamlit run app.py   # käynnistää apurin
```

- Yhteys asiakkuudenhallintaan (esim. Salesforce), jolloin apuri näkisi tapauksen historian.
- Neuvojien korjausten keruu ja niiden käyttö testiaineistona.
- Usein toistuvien kysymysten tunnistus, jotta ohjesivuja voi parantaa.
