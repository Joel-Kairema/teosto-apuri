"""Vaihe 2: etsii osioista ne, jotka liittyvät asiakkaan kysymykseen.

Haku perustuu merkkijonojen samankaltaisuuteen (TF-IDF ja 3–5 merkin palat).
Merkkipalat toimivat suomessa paremmin kuin kokonaiset sanat, koska samasta
sanasta on monta taivutusmuotoa: "tilitys", "tilityksen", "tilityksiä" jakavat
saman alun "tility", joten ne löytävät toisensa ilman erillistä perusmuotoistusta.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

OSIOTIEDOSTO = Path(__file__).parent / "data" / "osiot.jsonl"


@dataclass
class Osio:
    id: int
    url: str
    sivu: str
    otsikko: str
    teksti: str


@dataclass
class Osuma:
    osio: Osio
    pisteet: float


class Hakemisto:
    def __init__(self, tiedosto: Path = OSIOTIEDOSTO):
        if not tiedosto.exists():
            raise FileNotFoundError(
                f"Tiedostoa {tiedosto} ei löydy. Aja ensin: python keraa.py"
            )
        with tiedosto.open(encoding="utf-8") as f:
            self.osiot = [Osio(**json.loads(rivi)) for rivi in f if rivi.strip()]

        self.vektoroija = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, lowercase=True
        )
        # Otsikot painavat enemmän, joten ne lisätään tekstiin kahdesti.
        dokumentit = [f"{o.sivu} {o.otsikko} {o.otsikko} {o.teksti}" for o in self.osiot]
        self.matriisi = self.vektoroija.fit_transform(dokumentit)

    def hae(self, hakulauseet: list[str], k: int = 8) -> list[Osuma]:
        """Hakee jokaisella hakulauseella erikseen ja yhdistää parhaat osumat."""
        kyselyt = self.vektoroija.transform(hakulauseet)
        samankaltaisuudet = cosine_similarity(kyselyt, self.matriisi)
        # Jokaiselle osiolle otetaan paras pistemäärä minkä tahansa hakulauseen kanssa.
        parhaat = samankaltaisuudet.max(axis=0)
        jarjestys = parhaat.argsort()[::-1][:k]
        return [Osuma(self.osiot[i], float(parhaat[i])) for i in jarjestys if parhaat[i] > 0]
