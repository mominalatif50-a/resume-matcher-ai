# resume-matcher-ai

Candidate–job matching, built to run on a laptop CPU with no paid API keys.
All data is synthetic.

## Setup (Python 3.10+)

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1

# 2. Install pinned dependencies and this package
pip install -r requirements.txt

# 3. Generate the data and run the tests
python -m matcher.data_gen && pytest
```

In Windows PowerShell 5, run the two commands in step 3 on separate lines.

## Data (`data/synthetic/`, seed 42)

| File | Rows | Fields |
|---|---|---|
| `candidates.jsonl` | 300 | `candidate_id`, `city`, `years_exp`, `raw_skills`, `resume_text` |
| `jobs.jsonl` | 60 | `job_id`, `title`, `required_skills`, `preferred_skills`, `created_at` |
| `applications.jsonl` | 1,200 | `candidate_id`, `job_id`, `applied_at`, `shortlisted` |

Timestamps are UTC, from 2026-01-01 up to (not including) 2026-07-01.

Messiness is intentional: mixed casing, stray spaces, aliases, duplicate skills,
empty skill lists, terse resumes and fresh graduates.

`shortlisted` is a noisy function of skill overlap, role fit and experience.
City is not an input to it. Results on this data say nothing about real hiring.

## Reproducibility

The generator uses a local `random.Random(seed)`, fixed dates, sorted JSON keys
and LF line endings. Tests check that two separate processes give identical
bytes and that the committed files match the generator.
