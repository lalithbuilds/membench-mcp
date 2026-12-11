from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

from membench_mcp.client import McpClient, McpError  # noqa: E402
from membench_mcp.descriptor import (  # noqa: E402
    contains_norm, hit, load_subject, mrr, resolve_path)
from membench_mcp.suites import SUITES  # noqa: E402
from membench_mcp.suites.runner import SubjectRunner  # noqa: E402

FAKE_SERVER = [sys.executable, str(Path(__file__).parent / "fake_server.py")]

FAKE_DESCRIPTOR = {
    "name": "fake-memory",
    "command": FAKE_SERVER,
    "tools": {
        "create": {"name": "remember", "content_arg": "content"},
        "search": {"name": "recall", "query_arg": "q", "results_path": "[]"},
    },
    "verified": True,
}


@pytest.fixture()
def client():
    c = McpClient(FAKE_SERVER, timeout=15)
    yield c
    c.close()


def test_client_handshake_and_tools(client):
    names = client.tool_names()
    assert "remember" in names and "recall" in names


def test_client_call_roundtrip(client):
    out = client.call("remember", {"content": "hello world"})
    assert out == "stored"


def test_client_bad_tool_raises(client):
    with pytest.raises(McpError):
        client.call("does_not_exist", {})


def test_resolve_path():
    data = {"results": [{"content": "a"}, {"content": "b"}]}
    assert resolve_path(data, "results[].content") == ["a", "b"]
    assert resolve_path(["x", {"text": "y"}], "[]") == ["x", "y"]
    assert resolve_path("plain text", "") == ["plain text"]


def test_hit_and_mrr():
    texts = ["The amber-heron shipment arrived", "unrelated noise"]
    assert hit(texts, "amber-heron shipment")
    assert not hit(texts, "amber-heron Udaipur")
    assert mrr(texts, "amber-heron shipment", 5) == 1.0
    assert mrr(["noise", "amber-heron shipment"], "amber-heron", 5) == 0.5


def test_contains_norm_tolerates_prefixes():
    assert contains_norm("ID: 9 [Project: default]\nContent: The fox shipment.", "the fox shipment.")
    assert not contains_norm("different doc", "the fox shipment.")


def test_load_subject_validates():
    p = Path("/tmp/membench-test-subject.json")
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    s = load_subject(p)
    assert s.name == "fake-memory"
    assert s.verified is True
    assert s.tools["search"].query_arg == "q"
    bad = dict(FAKE_DESCRIPTOR); bad.pop("tools")
    p.write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        load_subject(p)


def _runner(tmp_path):
    desc = json.loads(json.dumps(FAKE_DESCRIPTOR))
    # isolate the fake server's module-level DOCS per run via a subprocess anyway
    c = McpClient(desc["command"], timeout=15)
    subject = load_subject.__wrapped__ if hasattr(load_subject, "__wrapped__") else None
    from membench_mcp.descriptor import Subject, ToolSpec
    sub = Subject(name="fake", command=desc["command"],
                  tools={"create": ToolSpec(name="remember", content_arg="content"),
                         "search": ToolSpec(name="recall", query_arg="q", results_path="[]")},
                  verified=True)
    return c, SubjectRunner(c, sub)


def test_recall_suite_end_to_end():
    c, runner = _runner(None)
    try:
        res = SUITES["recall"](runner, n_facts=5, n_distractors=3)
    finally:
        c.close()
    assert "metrics" in res and res["metrics"]["n_facts"] == 5
    assert 0.0 <= res["metrics"]["recall_at_5"] <= 1.0


def test_pollution_suite_flags_junk():
    c, runner = _runner(None)
    try:
        res = SUITES["pollution"](runner, n_facts=5, n_noise=9)
    finally:
        c.close()
    m = res["metrics"]
    assert set(m) >= {"recall_before", "recall_after", "junk_hit_rate",
                      "duplicate_amplification"}


def test_latency_suite_shape():
    c, runner = _runner(None)
    try:
        res = SUITES["latency"](runner, n_seed=3, n_searches=4, n_creates=2)
    finally:
        c.close()
    assert res["metrics"]["n_searches"] == 4
    assert res["metrics"]["search_p50_ms"] > 0


def test_cli_run_produces_result(tmp_path):
    p = tmp_path / "fake.json"
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    out = tmp_path / "res.json"
    proc = subprocess.run(
        [sys.executable, "-m", "membench_mcp", "run", "--subject", str(p),
         "--suite", "recall,latency", "--out", str(out)],
        capture_output=True, text=True, env={"PYTHONPATH": str(REPO / "src"), "PATH": "/usr/bin:/bin"},
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(out.read_text())
    assert data["subject"] == "fake-memory"
    assert "recall" in data["suites"]


def test_cli_doctor_exit_codes(tmp_path):
    p = tmp_path / "fake.json"
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    proc = subprocess.run(
        [sys.executable, "-m", "membench_mcp", "doctor", "--subject", str(p),
         "--noise", "6", "--facts", "3"],
        capture_output=True, text=True, env={"PYTHONPATH": str(REPO / "src"), "PATH": "/usr/bin:/bin"},
    )
    assert proc.returncode in (0, 1)  # 0 ok / 1 polluted — both are valid audits
    assert "memory doctor" in proc.stdout


def test_report_render(tmp_path):
    res = {"subject": "fake-memory", "verified": True,
           "suites": {"recall": {"metrics": {"recall_at_1": 0.5, "recall_at_5": 0.9,
                                             "mrr_at_5": 0.7, "n_facts": 5}}}}
    p = tmp_path / "r.json"
    p.write_text(json.dumps(res))
    from membench_mcp.report import load_results, render
    md = render(load_results([str(p)]))
    assert "fake-memory" in md and "0.9" in md
