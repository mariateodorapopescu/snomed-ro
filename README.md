# snomed-ro: codare SNOMED CT pe text clinic romanesc

Stare curenta 

| Componenta | Stare |
| --- | --- |
| `src/snomed_ro/preprocess.py` (normalizare, clauze, antete de sectiune) | implementat, minimal |
| `src/snomed_ro/lexicon.py` (potrivire exacta + prefix + fuzzy) | implementat, minimal |
| `src/snomed_ro/assertion.py` (cue-uri + sectiuni) | implementat, minimal |
| `src/snomed_ro/confidence.py` (Wilson, alegerea pragului) | implementat; increderea per potrivire e un **placeholder necalibrat** |
| `src/snomed_ro/evaluate.py` (triple P/R/F1, raport auto) | implementat |
| `src/snomed_ro/pipeline.py` + `scripts/predict` | implementat; ruleaza cap-coada |
| `src/snomed_ro/retrieve.py`, `rerank.py` (Nivelul 1) | **stub** (`NotImplementedError`) |
| `data/lexicon_ro.csv` | **seed mic** (cca 55 de randuri) doar ca sa ruleze pipeline-ul; de inlocuit cu lexiconul tau |
| `data/concept_relations.csv` | 20 de perechi parinte -> copil (verificate pe dev) |
| `notebooks/01_eda.ipynb` | rulat, cu outputuri |
| `notebooks/02..06_*.ipynb` | scheleturi (neexecutate) |
| `report/report.md` | schelet |

## Setup

```
python3 -m venv .venv && source .venv/bin/activate
make setup            # pip install -r requirements.txt
```

Pentru Nivelul 1 (todo): `bash scripts/fetch_models.sh` (cu internet), apoi la rulare **nu** e nevoie de retea.

## Comenzi

| Ce | Comanda |
| --- | --- |
| Reproduce rezultatele din raport (pe dev) | `make reproduce` (sau `bash scripts/reproduce.sh`) |
| Predictie | `scripts/predict <input.csv> <output.csv>` (sau `make predict IN=... OUT=...`) |
| Statisticile din datele dev (notebook rulat) | `make eda` |

Formatul de iesire: `id,concept_id,assertion,confidence,route`.

## Hardware si timp

Versiunea curenta (doar lexicon + fuzzy) ruleaza pe CPU, fara GPU. **De masurat si completat aici** dupa ce adaug Nivelul 1: procesor/RAM, durata pentru 350 de fragmente, daca merge fara GPU.

## Structura

```
data/raw/                 concepts.csv, dev_fragments.csv, dev_labels.csv (copiate)
data/lexicon_ro.csv       sinonime + abrevieri, cu coloana "sursa"
data/concept_relations.csv  parinte -> copil (specificitate)
models/                   ponderi (Nivelul 1), goale deocamdata
notebooks/                01..06 (vezi tabelul de mai sus)
src/snomed_ro/            codul (pipeline.py = orchestratorul, adaugat fata de schema din plan)
scripts/                  predict, reproduce.sh, fetch_models.sh
report/report.md          raportul (max 4 pagini)
```

## Resurse si licente (de completat)

- Date: furnizate de organizatori (`concepts.csv`, `dev_*.csv`).
- Lexicon si relatii: facute manual; fiecare rand din lexicon are sursa in coloana `sursa`.
- Modele pre-antrenate: *(niciunul momentan)*.
- Instrumente AI folosite: *(de completat: ce asistent, pentru ce)*.
# snomed-ro
