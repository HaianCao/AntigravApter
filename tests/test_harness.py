"""Finding out which Antigravity CLI is installed."""

import os
import subprocess
import sys

import pytest

from antigravapter import harness


@pytest.fixture(autouse=True)
def reset_probe_cache():
    harness._probe.cache_clear()
    yield
    harness._probe.cache_clear()


def script(tmp_path, text):
    path = tmp_path / "fixture.py"
    path.write_text(text, encoding="utf-8")
    return [sys.executable, str(path)]


@pytest.mark.parametrize(
    ("raw", "version"),
    [
        (b"1.6.5\n", (1, 6, 5)),
        (b"v1.10.0-beta.2\r\n", (1, 10, 0)),
        (b"", None),
        (b"1.6", None),
        (b"other tool 1.6.5", None),
        (b"\xff", None),
    ],
)
def test_parse_version(raw, version):
    assert harness.parse_version(raw) == version


@pytest.mark.parametrize(
    ("version", "expected"), [(None, False), ((1, 1, 13), True), ((1, 5, 99), True), ((1, 6, 0), False)]
)
def test_too_old(version, expected):
    assert harness.too_old(version) is expected


def test_the_probe_sees_no_credentials_and_leaves_the_profile_alone(tmp_path, monkeypatch):
    command = script(
        tmp_path,
        "import os,sys\n"
        "assert sys.argv[1:] == ['--version']\n"
        "assert 'UNUSUAL_CREDENTIAL_NAME' not in os.environ\n"
        "assert 'GEMINI_API_KEY' not in os.environ\n"
        "assert os.getcwd() != os.environ['USERPROFILE']\n"
        "assert os.environ['AGY_CLI_DISABLE_AUTO_UPDATE'] == 'true'\n"
        "print('1.6.5')\n",
    )
    monkeypatch.setenv("UNUSUAL_CREDENTIAL_NAME", "synthetic")
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic")
    before = dict(os.environ)
    assert harness.detect_version(command) == (1, 6, 5)
    assert os.environ == before


@pytest.mark.parametrize("text", ["print('1.6.5'); raise SystemExit(1)", "print('x' * 4096)"])
def test_an_unreadable_answer_is_an_unknown_version(tmp_path, text):
    assert harness.detect_version(script(tmp_path, text)) is None


@pytest.mark.parametrize("error", [OSError("private"), subprocess.TimeoutExpired("private", 3)])
def test_a_failed_probe_is_an_unknown_version(monkeypatch, error):
    def fail(*_, **options):
        assert options["timeout"] == harness.VERSION_PROBE_SECONDS
        raise error

    monkeypatch.setattr(harness.subprocess, "run", fail)
    assert harness.detect_version(["nonexistent-fixture"]) is None


def test_an_updated_cli_is_asked_again(tmp_path):
    command = script(tmp_path, "print('1.6.0')")
    assert harness.detect_version(command) == (1, 6, 0)
    script(tmp_path, "print('1.6.5')")
    assert harness.detect_version(command) == (1, 6, 5)
