import json
import subprocess

import pytest

from eval import guards


@pytest.fixture
def repo(tmp_path):
    def git(*arguments):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *arguments], cwd=tmp_path,
                       check=True, capture_output=True)

    for name in guards.LOCKED:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name, encoding="utf-8")
    git("init", "-q")
    return tmp_path, git


def test_new_cases_need_a_committed_lock(repo):
    root, git = repo
    with pytest.raises(SystemExit, match="Lock the settings"):
        guards.require_lock(root)
    guards.write_lock(root)
    with pytest.raises(SystemExit, match="Lock the settings"):
        guards.require_lock(root)  # written but not committed
    git("add", "-A")
    git("commit", "-qm", "lock")
    found = guards.require_lock(root)
    assert len(found["commit"]) == 40 and found["time"].startswith("20")


def test_any_change_after_the_lock_is_refused(repo):
    root, git = repo
    guards.write_lock(root)
    git("add", "-A")
    git("commit", "-qm", "lock")
    (root / "settings/ranking.json").write_text("changed", encoding="utf-8")
    with pytest.raises(SystemExit, match="settings/ranking.json"):
        guards.require_lock(root)


def test_line_endings_do_not_count_as_a_change(repo):
    root, _ = repo
    (root / "slh/text.py").write_bytes(b"a\nb\n")
    guards.write_lock(root)
    (root / "slh/text.py").write_bytes(b"a\r\nb\r\n")
    assert guards.changed_since_lock(root) == []


def test_the_lion_case_waits_for_the_other_results(repo):
    root, git = repo
    with pytest.raises(SystemExit, match="new, ai_new"):
        guards.require_results(["new", "ai_new"], root)
    (root / "eval/results").mkdir()
    (root / "eval/results/new.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="new"):
        guards.require_results(["new"], root)
    git("add", "-A")
    git("commit", "-qm", "results")
    guards.require_results(["new"], root)


def test_the_lock_covers_files_that_exist_in_this_repo():
    missing = {name for name in guards.LOCKED if not (guards.ROOT / name).exists()}
    assert missing <= {"settings/ai.json", "eval/ask_ai.py"}  # these two are made after this test
    assert json.dumps(guards.LOCKED).count("lion.json") == 1
