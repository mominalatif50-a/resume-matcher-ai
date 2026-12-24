import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from matcher.data_gen import END, START, generate

FILES = ("candidates.jsonl", "jobs.jsonl", "applications.jsonl")
COMMITTED = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def run_cli(out: Path, hash_seed: str, seed: int = 42) -> list[bytes]:
    subprocess.run(
        [sys.executable, "-m", "matcher.data_gen", "--seed", str(seed), "--out", str(out)],
        check=True, capture_output=True,
        env={**os.environ, "PYTHONHASHSEED": hash_seed},
    )
    return [(out / name).read_bytes() for name in FILES]


@pytest.fixture(scope="module")
def data():
    return generate(42)


def test_two_processes_are_byte_identical(tmp_path):
    assert run_cli(tmp_path / "a", "1") == run_cli(tmp_path / "b", "2")


def test_committed_data_matches_generator(tmp_path):
    assert run_cli(tmp_path, "0") == [(COMMITTED / name).read_bytes() for name in FILES]


def test_different_seed_changes_output():
    assert generate(42) != generate(43)


def test_counts_and_schema(data):
    expected = {
        "candidates": (300, {"candidate_id", "city", "years_exp", "raw_skills", "resume_text"}),
        "jobs": (60, {"job_id", "title", "required_skills", "preferred_skills", "created_at"}),
        "applications": (1200, {"candidate_id", "job_id", "applied_at", "shortlisted"}),
    }
    for name, (count, keys) in expected.items():
        assert len(data[name]) == count
        assert all(set(row) == keys for row in data[name])


def test_references_and_timestamps(data):
    created = {j["job_id"]: datetime.fromisoformat(j["created_at"].replace("Z", "+00:00"))
               for j in data["jobs"]}
    candidates = {c["candidate_id"] for c in data["candidates"]}
    assert len(candidates) == 300 and len(created) == 60

    pairs, months = set(), set()
    for app in data["applications"]:
        applied = datetime.fromisoformat(app["applied_at"].replace("Z", "+00:00"))
        assert app["candidate_id"] in candidates
        assert START <= created[app["job_id"]] <= applied < END
        assert app["shortlisted"] in (0, 1)
        pairs.add((app["candidate_id"], app["job_id"]))
        months.add(applied.month)
    assert len(pairs) == 1200
    assert months == {1, 2, 3, 4, 5, 6}


def test_messiness_is_present(data):
    skills = [s for c in data["candidates"] for s in c["raw_skills"]]
    assert {"Python", "python ", "Node.js", "NodeJS"} <= set(skills)
    assert any(c["years_exp"] == 0 for c in data["candidates"])
    assert any(not c["raw_skills"] for c in data["candidates"])
