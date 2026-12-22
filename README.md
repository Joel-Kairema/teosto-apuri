![Apuri](kuvakaappaus.png).

# Palveluneuvojan apuri (prototyyppi)

Tekoälyapuri, joka auttaa musiikintekijöiden ja kustantajien palveluneuvojaa vastaamaan
asiakkaiden kysymyksiin. Apuri lukee asiakkaan viestin, hakee vastauksen Teoston julkisilta
ohjesivuilta ja kirjoittaa vastausluonnoksen asiakkaan kielellä (suomi, ruotsi tai englanti).
Neuvoja tarkistaa luonnoksen ja lähettää sen itse.

> Tämä on henkilökohtainen harjoitusprojekti, ei Teoston virallinen työkalu. Se käyttää vain
> teosto.fi:n julkisia sivuja.

## Mitä apuri tekee

1. **Analysoi viestin.** Tunnistaa kielen ja aiheen, arvioi tarvitaanko asiakkaan omia tietoja
   (esim. tilitykset) ja muotoilee suomenkieliset hakulauseet.
2. **Hakee ohjeista.** Etsii teosto.fi:n ohjesivuilta sopivimmat kohdat.
3. **Kirjoittaa luonnoksen.** Vastaa vain löydettyjen lähteiden perusteella, näyttää lähdelinkit
   ja listaa asiat, jotka neuvojan pitää tarkistaa.
4. **Tarkistaa luonnoksen.** Erillinen tarkistajavaihe vertaa luonnosta lähteisiin ja
   nostaa esiin väitteet, joita lähteet eivät tue.
5. **Ohjaa vaikeat tapaukset ihmiselle.** Jos lähteet eivät riitä tai asia koskee asiakkaan omia
   tietoja, apuri sanoo sen suoraan eikä arvaa.

## Rakenne

| Tiedosto | Tehtävä |
|---|---|
| `keraa.py` | Kerää teosto.fi:n ohjesivut (Musiikin tekijälle, Usein kysyttyä) ja pilkkoo ne väliotsikoittain osioiksi |
| `haku.py` | Hakee osioista parhaat osumat (TF-IDF, merkkipalat, toimii hyvin suomen taivutusmuotojen kanssa) |
| `apuri.py` | Työnkulku: analyysi, haku, luonnos ja tarkistus. Käyttää Clauden rajapintaa ja rakenteisia vastauksia |
| `skills/teosto-asiakasvastaus/SKILL.md` | Vastausten kirjoitussäännöt omana skill-tiedostonaan: lähteet, kieli, sävy, rakenne ja milloin ohjataan ihmiselle. Samaa ohjetta voi käyttää myös esim. Copilot-agentissa |
| `app.py` | Selainkäyttöliittymä (Streamlit) |
| `testaa.py` | Ajaa testikysymykset läpi ja kirjoittaa tulokset arvioitavaksi |

## Käyttöönotto

Tarvitset Python 3.11:n tai uudemman ja Anthropic Console -tilin (platform.claude.com,
erillinen claude.ai-tilauksesta), jolla on vähän krediittiä. Yksi vastaus maksaa noin 3–4 senttiä.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Tunnukset: kirjaudu selaimella `ant auth login` tai aseta API-avain
export ANTHROPIC_API_KEY=sk-ant-...   # Windows PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."

python keraa.py        # kerää ohjesivut (n. 3–4 min), tulos data/osiot.jsonl
streamlit run app.py   # avaa apurin selaimeen
```

## Suunnitteluperiaatteet

- **Context engineering:** malli saa vain tehtävään tarvittavan tiedon: haetut ohjekohdat,
  analyysin tuloksen ja asiakkaan viestin selvästi merkittynä tiedoksi, ei ohjeiksi.
- **Orkestrointi:** jokaisella vaiheella on oma roolinsa ja oma vastausrakenteensa
  (analyysi, haku, luonnos, tarkistus). Vaiheita voi testata ja parantaa erikseen.
- **Skillit:** kirjoitussäännöt ovat koodista erillään omassa tiedostossaan, joten niitä
  voi muokata ilman ohjelmointia ja jakaa koko tiimille.
- **Ihminen päättää:** apuri ei lähetä mitään itse.

## Rajoitukset

- Tietopohja on vain julkiset sivut. Apuri ei näe asiakkaan omia tietoja, joten se ohjaa
  tilitys- ja rekisteröintikohtaiset kysymykset ihmiselle.
- Ohjesivut pitää kerätä uudelleen, kun ne muuttuvat.
- Haku perustuu sanojen samankaltaisuuteen. Isommassa käytössä semanttinen haku
  (upotukset) löytäisi myös eri sanoin ilmaistut asiat.
- Luonnos on aina tarkistettava. Apuri ei lähetä mitään itse.

## Jatkokehitysideoita

- Yhteys asiakkuudenhallintaan (esim. Salesforce), jolloin apuri näkisi tapauksen historian.
- Neuvojien korjausten keruu ja niiden käyttö testiaineistona.
- Usein toistuvien kysymysten tunnistus, jotta ohjesivuja voi parantaa.
