# FractionTutor: an ontology-driven Intelligent Tutoring System

FractionTutor is a web-based Intelligent Tutoring System (ITS) that teaches fractions to learners aged 10–13 (UK Key Stage 2/3). It was built for the module COM7032M.

An OWL 2 ontology holds the domain knowledge: concepts, prerequisites, questions, misconceptions, hints and worked examples. A Bayesian Knowledge Tracing learner model tracks how well each learner knows each concept. Together they choose what the learner practises next, find the misconception behind a wrong answer, and give graduated hints.

## Features

- **Ontology-driven content.** The tutor reads its knowledge from `ontology/fraction_tutor.owl`. The file opens in Protégé 5.x and can be classified with a reasoner.
- **Learner model.** Bayesian Knowledge Tracing updates mastery after every answer and unlocks concepts once their prerequisites are mastered.
- **Adaptive practice.** The tutor picks the next question to suit the learner's current mastery.
- **Misconception diagnosis.** A wrong answer is matched to a known misconception, and the learner gets feedback aimed at it.
- **Graduated hints.** Hints are given one at a time on request, followed by worked examples.
- **Optional AI tutor.** Learners can ask a Socratic tutor (Claude), which answers using the ontology. Without an API key, the tutor uses the ontology's hints instead.
- **Dashboard and pathway.** Learners can see their progress and their recommended next step.
- **Data rights.** Learners can export (`/my-data`) or delete all of their data.

## Project structure

```
app.py                  Flask web app (routes and views)
its/
  ontology_service.py   Loads and queries the OWL ontology
  learner_model.py      Bayesian Knowledge Tracing and recommendations
  diagnosis.py          Answer checking and misconception diagnosis
  llm_tutor.py          Optional AI tutor that answers from the ontology
  store.py              SQLite storage for learners and their attempts
ontology/
  build_ontology.py     Generates fraction_tutor.owl
  fraction_tutor.owl    The domain ontology
templates/, static/     HTML templates and CSS
tests/                  pytest test suite
evidence/               Screenshots, figures, Protégé output, test results
report/                 Scripts that build the written report (.docx)
```

## Getting started

Requires Python 3.10 or newer.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

The SQLite database (`data/its.db`) is created automatically on first run.

## Configuration (optional)

Environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | Turns on the AI tutor | not set (uses ontology hints) |
| `ITS_LLM_MODEL` | Claude model the AI tutor uses | `claude-haiku-5-5` |
| `ITS_SECRET_KEY` | Secret used to sign session cookies | random each run |
| `PORT` | Port the web server listens on | `5000` |

Never commit API keys to the repository. Set them as environment variables.

## Running the tests

```bash
pytest
```

## Rebuilding the ontology

```bash
python ontology/build_ontology.py
```
