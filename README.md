# resume-matcher-ai

Candidate–job matching, built to run on a laptop CPU with no paid API keys.
All data is synthetic.

## Setup (Python 3.10+)

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\\Scripts\\Activate.ps1

# 2. Install pinned dependencies and this package
pip install -r requirements.txt

# 3. Generate the data and run the tests
python -m matcher.data\_gen \&\& pytest
```

In Windows PowerShell 5, run the two commands in step 3 on separate lines.

## Data (`data/synthetic/`, seed 42)

|File|Rows|Fields|
|-|-|-|
|`candidates.jsonl`|300|`candidate\_id`, `city`, `years\_exp`, `raw\_skills`, `resume\_text`|
|`jobs.jsonl`|60|`job\_id`, `title`, `required\_skills`, `preferred\_skills`, `created\_at`|
|`applications.jsonl`|1,200|`candidate\_id`, `job\_id`, `applied\_at`, `shortlisted`|

Timestamps are UTC, from 2026-01-01 up to (not including) 2026-07-01.

Messiness is intentional: mixed casing, stray spaces, aliases, duplicate skills,
empty skill lists, terse resumes and fresh graduates.

`shortlisted` is a noisy function of skill overlap, role fit and experience.
City is not an input to it. Results on this data say nothing about real hiring.

## Reproducibility

The generator uses a local `random.Random(seed)`, fixed dates, sorted JSON keys
and LF line endings. Tests check that two separate processes give identical
bytes and that the committed files match the generator.

\## Windows Git Bash Setup



If you are using Git Bash on Windows, activate the virtual environment with:



```bash

source .venv/Scripts/activate

```



Then install dependencies and verify the project:



```bash

python -m pip install -r requirements.txt

python -m matcher.data\_gen

python -m pytest -q

```



Expected test result: `6 passed`.

## 🚀 Published on Agensi

**Resume Matcher Pro** is now live on Agensi!

Analyze resumes against job descriptions, calculate matching scores, identify missing skills, and rank suitable job opportunities.

- **Platform:** Agensi
- **Status:** Live
- **Listing:** https://www.agensi.io/skills/resume-matcher-pro
- **Price:** Free

Try the skill: [Resume Matcher Pro on Agensi](https://www.agensi.io/skills/resume-matcher-pro)


