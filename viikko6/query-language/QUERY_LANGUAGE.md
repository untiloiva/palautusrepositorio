# Kyselykieli

Kyselykielellä voi valita pelaajia kirjoittamalla ehdot merkkijonona. `parse` jäsentää merkkijonon ja palauttaa matcher-olion, jonka voi antaa `Statistics.matches`-metodille:

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

`parse` palauttaa matcher-olion, ei pelaajalistaa. `stats.matches` palauttaa ehdot täyttävät pelaajat alkuperäisessä järjestyksessä. Pelaajan tulostusmuodon määrittelee `Player.__str__`.

## Syntaksi

Kysely koostuu yhdestä tai useammasta ehdosta. Ehtoja voi yhdistää `and`- ja `or`-operaattoreilla, ryhmittää sulkeilla ja kieltää `not`-operaatiolla.

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = JOUKKUE` | Pelaajan joukkue on annettu tunnus. | `team = NYR` |
| `attribuutti >= luku` | Attribuutin arvo on vähintään luku. | `goals >= 10` |
| `attribuutti < luku` | Attribuutin arvo on lukua pienempi. | `assists < 20` |
| `not ehto` | Ehto tai sulkeissa oleva lauseke ei täyty. | `not goals >= 10` |
| `ehto and ehto` | Molempien ehtojen tulee täyttyä. | `team = NYR and goals >= 10` |
| `ehto or ehto` | Ainakin toisen ehdon tulee täyttyä. | `team = NYR or team = BOS` |
| `(lauseke)` | Sulkeissa oleva lauseke ryhmitellään yhdeksi kokonaisuudeksi. | `(team = NYR or team = BOS) and goals >= 10` |

Attribuutin nimen tulee vastata pelaajaolion attribuuttia. Pelaajalla on esimerkiksi `goals`- ja `assists`-attribuutit sekä laskettu `points`-ominaisuus. Lukuarvot ovat ei-negatiivisia kokonaislukuja. Joukkuevertailussa käytetään `=`-operaattoria, ja `=`-vertailu on sallittu vain joukkueelle.

Operaattorien sitovuusjärjestys vahvimmasta heikoimpaan:

1. `not`
2. `and`
3. `or`

Sulkeilla voi muuttaa oletusarvoista ryhmittelyä. Esimerkiksi:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

tulkitaan näin:

```text
(team = PHI and assists >= 10 and goals < 10)
or
(team = EDM and points >= 50)
```

```mermaid
flowchart LR
    Query["Kysely"] --> Or["or"]
    Or --> Phi["and: team = PHI<br/>assists >= 10<br/>goals < 10"]
    Or --> Edm["and: team = EDM<br/>points >= 50"]
```

Tämän kyselyn tulos tehtävän pelaaja-aineistolla on:

```text
Egor Zamula          PHI          3  + 12 = 15
Connor McDavid       EDM          26 + 74 = 100
Evan Bouchard        EDM          14 + 53 = 67
Rasmus Ristolainen   PHI          4  + 15 = 19
Nick Seeler          PHI          3  + 17 = 20
Leon Draisaitl       EDM          52 + 54 = 106
Cam York             PHI          4  + 13 = 17
Jamie Drysdale       PHI          7  + 13 = 20
Travis Sanheim       PHI          8  + 22 = 30
```

Virheellinen tai tyhjä kysely tuottaa `ValueError`-poikkeuksen. Esimerkiksi tuntematon operaattori, väärin sijoitettu sulje tai `points = 50` hylätään.

## Toteutuksen rakenne

Parseri sijaitsee tiedostossa `src/query_parser.py`. Se pilkkoo kyselyn tokeneiksi ja jäsentää ne rekursiivisesti operaattorien sitovuusjärjestyksessä. Parseri ei arvioi pelaajaehtoja itse, vaan kokoaa olemassa olevia QueryBuilder- ja matcher-olioita:

- `team = ...` muunnetaan `QueryBuilder.plays_in(...)`-kutsuksi.
- `>=` ja `<` muunnetaan `has_at_least(...)`- ja `has_fewer_than(...)`-kutsuiksi.
- `or`-haarat yhdistetään `QueryBuilder.one_of(...)`-metodilla.
- `and` ja `not` rakentavat olemassa olevat `And`- ja `Not`-matcherit.
- Sulkeet määräävät, miten alilausekkeet kootaan ennen yhdistämistä.

Lopuksi `Statistics.matches` kutsuu matcher-olion `test(player)`-metodia jokaiselle pelaajalle ja palauttaa ne pelaajat, joille testi onnistuu.

```mermaid
flowchart LR
    Text["Kyselymerkkijono"] --> Parse["parse"]
    Parse --> Tokens["Tokenisointi ja jäsennys"]
    Tokens --> Build["QueryBuilder ja matcher-oliot"]
    Players["Pelaaja-aineisto"] --> Matches["Statistics.matches"]
    Build --> Matches
    Matches --> Test["matcher.test(player)"]
    Test --> Result["Ehdot täyttävät pelaajat"]
```
