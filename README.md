# Zakat Calculator

[![CI](https://github.com/httpstalha/zakat-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/httpstalha/zakat-calculator/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Every Ramadan, households and shopkeepers across Pakistan sit down with a
calculator and the same confusing questions: is my wealth above the nisab —
and is that the gold nisab or the silver one? How do I value 22k jewellery,
shop inventory and udhaar that may never come back? Do my loans come off
first? What about ushr on the wheat harvest? **Zakat Calculator** answers the
arithmetic clearly, shows every assumption it made, and leaves the religious
ruling where it belongs — with a qualified scholar.

> **Disclaimer:** this is a calculation aid with configurable assumptions, not
> a fatwa. Metal rates, the nisab basis, debt treatment and fractions are all
> inputs you control. Please consult a qualified scholar for your personal
> ruling.

## Features

- **Nisab, both ways** — gold nisab (87.48 g) and silver nisab (612.36 g)
  valued at your own per-gram PKR rates, side by side with the difference
  explained. The silver basis is the lower threshold, so more savers cross
  it; the gold basis is higher. Basis is configurable (default: silver).
- **Full asset picture** — cash, bank balances, gold with karat purity
  adjustment (24/22/21/18k), silver, business inventory, trade receivables
  with a collectible fraction, investments/shares with a zakatable fraction,
  rental income held and other zakatable assets. Personal-use items (home,
  car, household goods) are excluded by design.
- **Debts handled honestly** — immediate debts are deducted; long-term loans
  are deducted only if you switch that option on, because scholars differ.
  Net wealth never drops below zero.
- **Clear verdict** — 2.5% of net wealth when it is at/above nisab and a
  lunar year (hawl) has passed; otherwise zakat due is zero with the exact
  reason and how far below nisab the wealth sits.
- **Ushr on produce** — rain-fed 10%, irrigated 5%, mixed 7.5%, due at/above
  the 5-wasq threshold (~653 kg, configurable), in kilograms and PKR.
- **Livestock thresholds** — simplified table-driven sheep/goat (from 40
  head) and cattle (from 30 head, tabi'/musinnah) schedules.
- **Payment planner** — split the amount due into monthly or single
  instalments that sum exactly to the paisa, track paid vs remaining, with a
  reminder note on recipient categories (Qur'an 9:60) — scheduling only, no
  distribution ruling.
- **Roman Urdu summary** — a ready-to-share summary of the calculation for
  family WhatsApp groups, plus asset-breakdown percentages and sensitivity
  of the result to gold/silver rate changes.
- **Three interfaces** — FastAPI service, Streamlit dashboard and a CLI, plus
  CSV import of your figures and JSON report export. Money is handled with
  `Decimal` and rounded to the paisa consistently everywhere.

## Quick start

```bash
pip install -r requirements.txt
pip install -e .

# Sample household and shopkeeper, end to end
zakat-calculator demo

# Nisab at your local rates (PKR per gram)
zakat-calculator nisab --gold-rate 24000 --silver-rate 320

# Your own figures
zakat-calculator calculate --cash 250000 --bank 640000 \
  --gold-grams 58.32 --gold-karat 22 --debts 45000

# Or from a CSV file (see data/sample_household.csv for the format)
zakat-calculator calculate --input data/sample_shopkeeper.csv

# Ushr and instalment planning
zakat-calculator ushr --kg 2000 --irrigation rain_fed --price-per-kg 120
zakat-calculator plan --due 25000 --months 12 --paid 5000
```

Example output (illustrative rates — always enter the current market rate):

```text
{
  "net_wealth_pkr": 1000000.0,
  "nisab_pkr": 195955.2,
  "nisab_basis": "silver",
  "eligible": true,
  "zakat_due_pkr": 25000.0,
  ...
}
Assalam o Alaikum, meri zakat ki calculation ye hai:
Kul zakatable maal (qarz nikaal kar): PKR 1,000,000.00
Nisab (silver ki bunyaad par): PKR 195,955.20
Zakat wajib (2.5%): PKR 25,000.00
```

## API

```bash
uvicorn zakatcalc.api:app --reload
```

| Endpoint | Description |
| --- | --- |
| `GET /health` | Service status and disclaimer |
| `GET /nisab?gold_rate_per_gram=&silver_rate_per_gram=` | Both nisab values in PKR |
| `POST /calculate` | Monetary zakat with breakdown and Roman Urdu summary |
| `POST /ushr` | Ushr on agricultural produce |
| `POST /plan` | Instalment plan for an amount due |
| `GET /livestock?sheep_goats=&cattle=` | Livestock zakat due |

## Dashboard

```bash
streamlit run app.py
```

Enter metal rates and assets in the sidebar/tabs to see the verdict, asset
breakdown chart, rate sensitivity table, ushr and an instalment plan.

## Docker

```bash
docker compose up --build
# API on http://localhost:8000, dashboard on http://localhost:8501
```

## Project structure

```text
src/zakatcalc/
  models.py      Assets, Liabilities, MetalRates, Decimal money handling
  nisab.py       Gold/silver nisab thresholds and comparison
  calculator.py  Monetary zakat: breakdown, debts, hawl, verdict
  ushr.py        Ushr on produce (10% / 5% / 7.5%)
  livestock.py   Sheep/goat and cattle threshold tables
  planner.py     Instalment splitting, paid vs remaining
  messages.py    Roman Urdu / English summaries
  analytics.py   Breakdown percentages, rate sensitivity
  dataio.py      CSV/JSON import, JSON report export
  sample.py      Sample household and shopkeeper
  schemas.py     Pydantic API schemas
  api.py         FastAPI application
  cli.py         Command-line interface
app.py           Streamlit dashboard
data/            Sample household and shopkeeper CSV files
eval/run_eval.py Offline hand-checkable scenario evaluation
tests/           Pytest suite
```

## Testing and evaluation

```bash
python -m pytest -q
python eval/run_eval.py
```

The evaluation runs deterministic scenarios whose expected values can be
checked by hand from the stated rates — nisab boundaries, karat conversion,
debt handling, ushr rates, livestock thresholds and instalment rounding —
and exits non-zero if any scenario fails.

## Configuration

Copy `.env.example` to `.env` to override the project name, default nisab
basis and placeholder metal rates.

## License

MIT — see [LICENSE](LICENSE).
