"""Seeded synthetic data: candidates, jobs and application outcomes.

Usage: python -m matcher.data_gen [--seed 42] [--out data/synthetic]

Determinism rules: one local random.Random, no wall-clock time, no iteration
over sets, sorted JSON keys and LF line endings on every OS.
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

N_CANDIDATES, N_JOBS, N_APPLICATIONS = 300, 60, 1200
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 7, 1, tzinfo=timezone.utc)  # exclusive

CITIES = ["Bengaluru", "Berlin", "Dubai", "Karachi", "Lahore", "London",
          "Singapore", "Toronto"]

# canonical skill -> messy spellings seen in resumes
ALIASES = {
    "Python": ["Python", "python ", "PYTHON", "Python3"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "node js"],
    "React": ["React", "ReactJS", "react.js"],
    "SQL": ["SQL", "sql", " Sql"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "postgresql"],
    "Docker": ["Docker", "docker "],
    "Kubernetes": ["Kubernetes", "K8s", "kubernetes"],
    "AWS": ["AWS", "Amazon Web Services", "aws"],
    "Machine Learning": ["Machine Learning", "ML", "machine-learning"],
    "PyTorch": ["PyTorch", "pytorch", "Torch"],
    "scikit-learn": ["scikit-learn", "sklearn", "Scikit Learn"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Git": ["Git", "git", "GIT "],
    "Java": ["Java", "java"],
    "Excel": ["Excel", "MS Excel", "excel "],
}

ROLES = {
    "Backend Engineer": ["Python", "FastAPI", "SQL", "PostgreSQL", "Docker", "Git", "Java", "AWS"],
    "Frontend Engineer": ["JavaScript", "React", "Node.js", "Git", "AWS", "Docker"],
    "ML Engineer": ["Python", "Machine Learning", "PyTorch", "scikit-learn", "Docker", "SQL", "AWS"],
    "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "Git", "Python", "PostgreSQL"],
    "Data Analyst": ["SQL", "Excel", "Python", "scikit-learn", "PostgreSQL"],
}


def _timestamp(rng: random.Random, start: datetime, end: datetime) -> datetime:
    """Whole-second timestamp in [start, end)."""
    return start + timedelta(seconds=rng.randrange(int((end - start).total_seconds())))


def _iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _candidate(rng: random.Random, number: int) -> tuple[dict, dict]:
    """Return the public record and the hidden truth used to label outcomes."""
    role = rng.choice(list(ROLES))
    fresh_grad = rng.random() < 0.18
    years = 0 if fresh_grad else rng.randint(1, 15)

    pool = ROLES[role]
    count = rng.randint(1, 2) if fresh_grad else rng.randint(3, len(pool))
    skills = rng.sample(pool, count)
    if not fresh_grad and rng.random() < 0.35:  # off-role skill
        skills.append(rng.choice([s for s in ALIASES if s not in skills]))

    raw = [rng.choice(ALIASES[s]) for s in skills]
    if rng.random() < 0.06:  # duplicate under another spelling
        raw.append(rng.choice(ALIASES[rng.choice(skills)]))
    if rng.random() < 0.04:  # sparse profile: skills field left empty
        raw = []

    listed = ", ".join(s.strip() for s in raw) or "not listed"
    if fresh_grad:
        text = f"Recent graduate seeking a {role} role. Skills: {listed}."
    elif rng.random() < 0.10:
        text = f"{role}. {listed}."  # terse resume
    else:
        text = (f"{role} with {years} year(s) of experience. Skills: {listed}. "
                f"Delivered {rng.randint(1, 9)} projects in a team setting.")

    record = {"candidate_id": f"C{number:04d}", "city": rng.choice(CITIES),
              "years_exp": years, "raw_skills": raw, "resume_text": text}
    return record, {"role": role, "skills": skills, "years": years}


def _job(rng: random.Random, number: int) -> tuple[dict, dict]:
    role = rng.choice(list(ROLES))
    picked = rng.sample(ROLES[role], rng.randint(4, 5))
    required, preferred = picked[:3], picked[3:]
    level, min_years = rng.choice([("Junior", 0), ("Mid", 3), ("Senior", 6)])
    # Jobs open in the first five months so each has time to get applications.
    created = _timestamp(rng, START, datetime(2026, 6, 1, tzinfo=timezone.utc))

    record = {
        "job_id": f"J{number:03d}",
        "title": f"{level} {role}",
        "required_skills": [rng.choice(ALIASES[s]) for s in required],
        "preferred_skills": [rng.choice(ALIASES[s]) for s in preferred],
        "created_at": _iso(created),
    }
    truth = {"role": role, "required": required, "preferred": preferred,
             "min_years": min_years, "created": created}
    return record, truth


def _shortlisted(rng: random.Random, cand: dict, job: dict) -> int:
    """Noisy label from skill fit and experience. City is deliberately ignored."""
    required = sum(s in cand["skills"] for s in job["required"]) / len(job["required"])
    preferred = sum(s in cand["skills"] for s in job["preferred"]) / len(job["preferred"])
    chance = 0.03 + 0.50 * required + 0.15 * preferred
    chance += 0.10 if cand["role"] == job["role"] else 0.0
    chance += 0.10 if cand["years"] >= job["min_years"] else -0.10
    return int(rng.random() < min(max(chance, 0.02), 0.95))


def generate(seed: int = 42) -> dict[str, list[dict]]:
    """Build the whole dataset in memory."""
    rng = random.Random(seed)
    candidates = [_candidate(rng, i) for i in range(1, N_CANDIDATES + 1)]
    jobs = [_job(rng, i) for i in range(1, N_JOBS + 1)]

    applications: list[dict] = []
    seen: set[tuple[int, int]] = set()  # membership checks only, never iterated
    while len(applications) < N_APPLICATIONS:
        c, j = rng.randrange(N_CANDIDATES), rng.randrange(N_JOBS)
        cand, job = candidates[c][1], jobs[j][1]
        # Candidates mostly apply within their own field.
        if (c, j) in seen or (cand["role"] != job["role"] and rng.random() < 0.8):
            continue
        seen.add((c, j))
        applications.append({
            "candidate_id": candidates[c][0]["candidate_id"],
            "job_id": jobs[j][0]["job_id"],
            "applied_at": _iso(_timestamp(rng, job["created"], END)),
            "shortlisted": _shortlisted(rng, cand, job),
        })
    applications.sort(key=lambda a: (a["applied_at"], a["candidate_id"], a["job_id"]))

    return {"candidates": [r for r, _ in candidates],
            "jobs": [r for r, _ in jobs],
            "applications": applications}


def write_jsonl(dataset: dict[str, list[dict]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in dataset.items():
        body = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
        (out_dir / f"{name}.jsonl").write_bytes(body.encode("utf-8"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("data/synthetic"))
    args = parser.parse_args(argv)

    dataset = generate(args.seed)
    write_jsonl(dataset, args.out)
    for name, rows in dataset.items():
        print(f"{name}: {len(rows)} rows -> {args.out / (name + '.jsonl')}")


if __name__ == "__main__":
    main()
