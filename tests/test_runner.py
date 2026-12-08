import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import run_main  # noqa: E402


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit):
        run_main.check_ready(str(tmp_path))


def test_refuses_changed_file(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        run_main.check_ready(str(tmp_path))


def test_open_new_refuses_overwrite(tmp_path):
    p = tmp_path / "r.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        run_main.integrity.open_new(str(p))


def test_conditions_share_score_set():
    for start, _ in run_main.CONDITIONS.values():
        assert start == run_main.SCORE_SET[0]
    assert run_main.CONDITIONS["L"][1] > run_main.CONDITIONS["S"][1]
