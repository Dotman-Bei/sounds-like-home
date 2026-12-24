from types import SimpleNamespace

import pytest

from slh import __main__ as run


@pytest.fixture
def web(tmp_path, monkeypatch):
    """A repo folder with pages that are not built yet, and a record of the commands that were run."""
    (tmp_path / "web").mkdir()
    (tmp_path / "web/index.html").write_text("source", encoding="utf-8")
    commands = []
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "PAGES", tmp_path / "web/dist")
    monkeypatch.setattr(run.shutil, "which", lambda name: "npm")
    monkeypatch.setattr(run.subprocess, "run", lambda command, cwd: commands.append(command[1:]) or SimpleNamespace(returncode=0))
    return tmp_path, commands


def test_pages_are_built_the_first_time_only(web):
    folder, commands = web
    run.build_pages()
    assert commands == [["ci"], ["run", "build"]]
    (folder / "web/dist").mkdir()
    (folder / "web/dist/index.html").write_text("page", encoding="utf-8")
    run.build_pages()
    assert len(commands) == 2


def test_the_api_still_runs_without_node_or_before_the_pages_exist(web, monkeypatch, capsys):
    folder, commands = web
    monkeypatch.setattr(run.shutil, "which", lambda name: None)
    run.build_pages()
    assert "Node is not installed" in capsys.readouterr().out
    (folder / "web/index.html").unlink()
    run.build_pages()
    assert commands == []


def test_a_failed_build_stops_with_a_message(web, monkeypatch):
    monkeypatch.setattr(run.subprocess, "run", lambda command, cwd: SimpleNamespace(returncode=1))
    with pytest.raises(SystemExit, match="could not be built"):
        run.build_pages()


def test_only_this_computer_can_connect_and_requests_are_not_logged(monkeypatch):
    seen = {}
    monkeypatch.setattr(run, "build_pages", lambda: None)
    monkeypatch.setattr(run.uvicorn, "run", lambda app, **options: seen.update(options, app=app))
    run.main()
    assert seen["app"] == "app:app" and seen["host"] == "127.0.0.1" and seen["access_log"] is False
