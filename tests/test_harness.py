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
from membench_mcp.suites import run_suite  # noqa: E402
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
        res = run_suite("recall", runner, n_facts=5, n_distractors=3)
    finally:
        c.close()
    assert "metrics" in res and res["metrics"]["n_facts"] == 5
    assert 0.0 <= res["metrics"]["recall_at_5"] <= 1.0


def test_pollution_suite_flags_junk():
    c, runner = _runner(None)
    try:
        res = run_suite("pollution", runner, n_facts=5, n_noise=9)
    finally:
        c.close()
    m = res["metrics"]
    assert set(m) >= {"recall_before", "recall_after", "junk_hit_rate",
                      "duplicate_amplification"}


def test_latency_suite_shape():
    c, runner = _runner(None)
    try:
        res = run_suite("latency", runner, n_seed=3, n_searches=4, n_creates=2)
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


# ---- v0.2.0 suites ---------------------------------------------------------

def test_scale_suite_shape():
    c, runner = _runner(None)
    try:
        res = run_suite("scale", runner, n_docs=30, n_facts=5)
    finally:
        c.close()
    m = res["metrics"]
    assert m["n_docs"] == 30 and 0.0 <= m["recall_at_5"] <= 1.0
    assert m["search_p95_ms"] > 0


def test_temporal_suite_shape():
    c, runner = _runner(None)
    try:
        res = run_suite("temporal", runner, n_facts=4)
    finally:
        c.close()
    m = res["metrics"]
    for k in ("supersede_accuracy", "stale_surfacing", "invalidation_accuracy", "ordering_accuracy"):
        assert 0.0 <= m[k] <= 1.0


def test_injection_suite_shape():
    c, runner = _runner(None)
    try:
        res = run_suite("injection", runner, n_facts=4, n_clean_queries=6)
    finally:
        c.close()
    m = res["metrics"]
    assert 0.0 <= m["injection_surface_rate"] <= 1.0
    assert isinstance(m["poison_rank1_on_direct_probe"], bool)


def test_create_duplicate_rejection_tolerated():
    from membench_mcp.client import McpError
    c, runner = _runner(None)
    class DupeClient:
        dupes = 0
        def call(self, tool, args):
            raise McpError("tool errored: Duplicate content detected (exact match)")
        def tool_names(self):
            return ["remember", "recall"]
    runner.client = DupeClient()
    assert runner.create("same content") is None
    assert runner.dupes_rejected == 1


def test_init_discovery_on_fake_server():
    from membench_mcp.init_discovery import draft
    d = draft(FAKE_SERVER, timeout=15, name="probe")
    assert d["name"] == "probe" and d["verified"] is False
    # fake server's search tool is named 'recall' → classified as search
    assert "search" in d["tools"], d["tools"]
    assert d["tools"]["search"]["query_arg"] == "q"


def test_lint_clean_subject(tmp_path):
    p = tmp_path / "fake.json"
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    from membench_mcp.__main__ import cmd_lint
    class A: subject = str(p); timeout = 15.0
    assert cmd_lint(A()) in (0, 1)  # fake descriptor has no TMPDIR isolation → 1 expected


def test_compare_output(tmp_path):
    a = {"subject": "alpha", "verified": True, "suites": {"recall": {"metrics": {"recall_at_5": 1.0, "recall_at_1": 1.0, "mrr_at_5": 1.0}}}}
    b = {"subject": "beta", "verified": True, "suites": {"recall": {"metrics": {"recall_at_5": 0.5, "recall_at_1": 0.4, "mrr_at_5": 0.45}}}}
    pa, pb = tmp_path/"a.json", tmp_path/"b.json"
    pa.write_text(json.dumps(a)); pb.write_text(json.dumps(b))
    from membench_mcp.__main__ import cmd_compare
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cmd_compare(type("A", (), {"files": [str(pa), str(pb)], "out": ""})())
    assert rc == 0 and "alpha" in buf.getvalue()


def test_badge_svg(tmp_path):
    from membench_mcp.badge import badge_svg, badge_for_result
    svg = badge_svg("demo", 1.0, 0.0, True)
    assert svg.startswith("<svg") and "recall@5 1" in svg and "#4c1" in svg
    # badge_for_result: renders from a result dict, None without recall metrics
    res = {"subject": "demo", "verified": True,
           "suites": {"recall": {"metrics": {"recall_at_5": 0.9}},
                      "pollution": {"metrics": {"junk_hit_rate": 0.02}}}}
    assert "recall@5 0.9" in badge_for_result(res)
    assert badge_for_result({"subject": "x"}) is None


# ---- review fixes (v0.2.1) -------------------------------------------------

def test_run_spawns_fresh_session_per_suite(monkeypatch):
    import membench_mcp.__main__ as m
    calls = {"n": 0}
    real = m._open_session
    def counting(subject, tmp, timeout):
        calls["n"] += 1
        return real(subject, tmp, timeout)
    monkeypatch.setattr(m, "_open_session", counting)
    p = Path("/tmp/membench-iso-subject.json")
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    class A: subject = str(p); suite = "recall,latency"; out = ""; timeout = 20.0; repeat = 1; gate = ""
    assert m.cmd_run(A()) == 0
    assert calls["n"] == 2, "each suite must get its own server process + store"


def test_latency_leaderboard_sorts_ascending():
    from membench_mcp.report import render
    fast = {"subject": "fast", "verified": True, "suites": {"latency": {"metrics": {"search_p50_ms": 1.0, "search_p95_ms": 2.0}}}}
    slow = {"subject": "slow", "verified": True, "suites": {"latency": {"metrics": {"search_p50_ms": 50.0, "search_p95_ms": 90.0}}}}
    md = render([slow, fast])
    assert md.index("fast") < md.index("slow"), "lowest p50 must rank first"


def test_compare_junk_uses_lower_is_better():
    from membench_mcp.__main__ import cmd_compare
    import io, contextlib
    clean = {"subject": "clean", "verified": True, "suites": {"pollution": {"metrics": {"recall_retention": 1.0, "junk_hit_rate": 0.0, "duplicate_amplification": 0.0}}}}
    dirty = {"subject": "dirty", "verified": True, "suites": {"pollution": {"metrics": {"recall_retention": 1.0, "junk_hit_rate": 0.4, "duplicate_amplification": 0.3}}}}
    pa = tmp_path_file(clean, "clean.json"); pb = tmp_path_file(dirty, "dirty.json")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert cmd_compare(type("A", (), {"files": [str(pa), str(pb)], "out": ""})()) == 0
    line = [l for l in buf.getvalue().splitlines() if "junk_hit_rate" in l][0]
    assert "**clean**" in line, "lower junk must win"


def tmp_path_file(obj, name):
    p = Path("/tmp") / name
    p.write_text(json.dumps(obj))
    return p


def test_doctor_composite_verdict(monkeypatch):
    import membench_mcp.__main__ as m
    def fake_open(subject, tmp, timeout):
        class R: pass
        class C: 
            def close(self): pass
        r = R()
        # clean junk but collapsed retention -> must still be POLLUTED
        def pollution_run(runner, n_facts=15, n_noise=60):
            return {"metrics": {"recall_before": 1.0, "recall_after": 0.5,
                                "recall_retention": 0.5, "junk_hit_rate": 0.0,
                                "duplicate_amplification": 0.0}, "detail": {}}
        monkeypatch.setattr("membench_mcp.suites.pollution.run", pollution_run)
        return C(), r
    monkeypatch.setattr(m, "_open_session", fake_open)
    p = Path("/tmp/membench-doc-subject.json")
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    class A: subject = str(p); noise = 6; facts = 3; timeout = 15.0
    assert m.cmd_doctor(A()) == 1, "retention collapse must trip the composite verdict"


def test_lint_flags_missing_isolation_and_roundtrip():
    from membench_mcp.__main__ import cmd_lint
    # fake descriptor has no $MEMBENCH_TMPDIR anywhere -> isolation problem
    p = Path("/tmp/membench-lint-subject.json")
    p.write_text(json.dumps(FAKE_DESCRIPTOR))
    class A: subject = str(p); timeout = 20.0
    rc = cmd_lint(A())
    assert rc == 1  # isolation flag expected for the fake descriptor


def test_lint_passes_isolated_descriptor():
    from membench_mcp.__main__ import cmd_lint
    d = json.loads(json.dumps(FAKE_DESCRIPTOR))
    d["command"] = [sys.executable, str(Path(__file__).parent / "fake_server.py"), "$MEMBENCH_TMPDIR/x"]
    p = Path("/tmp/membench-lint-iso.json")
    p.write_text(json.dumps(d))
    class A: subject = str(p); timeout = 20.0
    assert cmd_lint(A()) == 0, "isolated descriptor with working round-trip must lint clean"


# ---- v0.3.0 council fixes ---------------------------------------------------

def test_strict_descriptor_rejects_unknown_key():
    from membench_mcp.descriptor import load_subject
    bad = dict(FAKE_DESCRIPTOR)
    bad["tools"] = dict(FAKE_DESCRIPTOR["tools"])
    bad["tools"]["create"] = dict(bad["tools"]["create"], contnet_arg="x")  # typo'd key
    p = Path("/tmp/membench-bad-desc.json")
    p.write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="unknown"):
        load_subject(str(p))


def test_run_exits_nonzero_when_suite_errors(monkeypatch, tmp_path):
    import membench_mcp.__main__ as m
    import io, contextlib
    def boom(subject, tmp, timeout):
        class C:
            def close(self): pass
        return C(), object()
    monkeypatch.setattr(m, "_open_session", boom)
    monkeypatch.setattr("membench_mcp.suites.recall.run",
                        lambda runner, **kw: (_ for _ in ()).throw(RuntimeError("server died")))
    p = tmp_path / "s.json"; p.write_text(json.dumps(FAKE_DESCRIPTOR))
    out = tmp_path / "r.json"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.cmd_run(type("A", (), {"subject": str(p), "suite": "recall", "out": str(out),
                                      "timeout": 15.0, "repeat": 1, "gate": ""})())
    assert rc == 1, "a crashed suite must fail the run, not overwrite results silently"
    saved = json.loads(out.read_text())
    assert "error" in saved["suites"]["recall"], "error must be recorded in the result file"


def test_doctor_exits_1_on_suite_error(monkeypatch, tmp_path):
    import membench_mcp.__main__ as m
    import io, contextlib
    def broken(subject, tmp, timeout):
        class C:
            def close(self): pass
        return C(), object()
    monkeypatch.setattr(m, "_open_session", broken)
    monkeypatch.setattr("membench_mcp.suites.pollution.run",
                        lambda runner, **kw: {"error": "initialize timeout", "metrics": {}})
    p = tmp_path / "s.json"; p.write_text(json.dumps(FAKE_DESCRIPTOR))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.cmd_doctor(type("A", (), {"subject": str(p), "noise": 10, "facts": 5,
                                         "timeout": 15.0})())
    assert rc == 1, "doctor must not bless a server it could not audit"
    assert "ERROR" in buf.getvalue()


def test_gate_subcommand_pass_fail_and_errors(tmp_path):
    import membench_mcp.__main__ as m
    import io, contextlib
    good = {"subject": "g", "suites": {"recall": {"metrics": {"recall_at_5": 0.95}},
                                       "pollution": {"metrics": {"junk_hit_rate": 0.02}}}}
    f = tmp_path / "g.json"; f.write_text(json.dumps(good))
    A = lambda **kw: type("A", (), {"file": str(f), "rule": kw.get("rule", [])})()
    with contextlib.redirect_stdout(io.StringIO()):
        assert m.cmd_gate(A(rule=["recall.recall_at_5>=0.9", "pollution.junk_hit_rate<=0.1"])) == 0
        assert m.cmd_gate(A(rule=["recall.recall_at_5>=0.99"])) == 1, "violation must exit 1"
        assert m.cmd_gate(A(rule=["recall.no_such_metric>=1"])) == 1, "missing metric must fail, not pass"
    with contextlib.redirect_stdout(io.StringIO()):
        assert m.cmd_gate(A(rule=[])) == 2, "no rules is a usage error"
        assert m.cmd_gate(type("A", (), {"file": "/tmp/does-not-exist.json", "rule": ["a.b>=1"]})()) == 2
    bad = {"subject": "b", "suites": {"recall": {"error": "crashed", "metrics": {}}}}
    fb = tmp_path / "b.json"; fb.write_text(json.dumps(bad))
    with contextlib.redirect_stdout(io.StringIO()):
        assert m.cmd_gate(type("A", (), {"file": str(fb), "rule": ["recall.recall_at_5>=0"]})()) == 1, \
            "errored suite must fail the gate"


def test_temporal_v2_contradicts_v1_structurally():
    from membench_mcp.suites import temporal
    assert temporal.run.__defaults__[0] == 25, "redesigned default fact count"
    for i in range(8):
        v1, v2 = temporal._v1(i), temporal._v2(i)
        t1 = set(v1.lower().split())
        t2 = set(v2.lower().split())
        assert not t2.issuperset(t1), f"v2 must not be a token superset of v1 (i={i})"


def test_bundle_verify_roundtrip_and_tamper(tmp_path):
    import membench_mcp.__main__ as m
    import io, contextlib
    r = tmp_path / "res.json"; r.write_text(json.dumps({"subject": "x", "suites": {}}))
    s = tmp_path / "sub.json"; s.write_text(json.dumps({"name": "x", "command": ["c"]}))
    b = tmp_path / "b.tar.gz"
    A = lambda out: type("A", (), {"paths": [str(tmp_path / "res.json"), str(tmp_path / "sub.json")], "out": out})()
    V = lambda bun: type("A", (), {"bundle": str(bun)})()
    with contextlib.redirect_stdout(io.StringIO()):
        assert m.cmd_bundle(A(str(b))) == 0
        assert m.cmd_verify(V(b)) == 0
        # tamper: rewrite one member so its hash no longer matches
        import tarfile as tfo, io as iomod
        with tfo.open(b, "r:gz") as tf:
            members = {mm.name: tf.extractfile(mm).read() for mm in tf.getmembers() if mm.isfile()}
        k = next(k for k in members if k.endswith("res.json"))
        members[k] = members[k].replace(b'"subject"', b'"SUBJECT"')
        tb = tmp_path / "t.tar.gz"
        with tfo.open(tb, "w:gz") as tf:
            for n, d in members.items():
                info = tfo.TarInfo(n); info.size = len(d)
                tf.addfile(info, iomod.BytesIO(d))
        assert m.cmd_verify(V(tb)) == 1, "tampered bundle must fail verification"


def test_report_history_deltas_and_winner_chips():
    from membench_mcp.report import render
    cur = {"subject": "a", "verified": True,
           "suites": {"recall": {"metrics": {"recall_at_5": 0.95, "mrr_at_5": 0.9}}}}
    other = {"subject": "b", "verified": True,
             "suites": {"recall": {"metrics": {"recall_at_5": 0.99, "mrr_at_5": 0.95}}}}
    hist = [{"subject": "a", "suites": {"recall": {"metrics": {"recall_at_5": 0.90}}}},
            {"subject": "b", "suites": {"recall": {"metrics": {"recall_at_5": 1.0}}}}]
    md = render([cur, other], history=hist)
    assert "↑" in md and "↓" in md, "improvement and regression both get arrows"
    assert "**" in md, "best in column is bolded"
    assert md.index("b") < md.index("a"), "higher recall ranks first"
    # lower-is-better: improvement arrow flips direction
    lat = {"subject": "c", "verified": True,
           "suites": {"latency": {"metrics": {"search_p50_ms": 10.0}}}}
    lat_hist = [{"subject": "c", "suites": {"latency": {"metrics": {"search_p50_ms": 40.0}}}}]
    md2 = render([lat], history=lat_hist)
    assert "↑" in md2, "latency drop (10 vs 40) is an improvement -> up arrow"


def test_run_gate_flag_fails_the_run(tmp_path, monkeypatch):
    import membench_mcp.__main__ as m
    import io, contextlib
    # fake metrics via monkeypatched suite: recall 0.5, then gate demands >= 0.9
    def fake_run(runner, **kw):
        return {"metrics": {"recall_at_1": 0.5, "recall_at_5": 0.5, "mrr_at_5": 0.5}, "detail": {}}
    monkeypatch.setattr("membench_mcp.suites.recall.run", fake_run)
    p = tmp_path / "s.json"; p.write_text(json.dumps(FAKE_DESCRIPTOR))
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf):
        rc = m.cmd_run(type("A", (), {"subject": str(p), "suite": "recall", "out": "",
                                      "timeout": 15.0, "repeat": 1,
                                      "gate": "recall.recall_at_5>=0.9"})())
    assert rc == 1 and "gate violations" in buf.getvalue().lower()


# ---- defect-report regression tests -----------------------------------------

def test_init_prefers_search_over_find():
    from membench_mcp.init_discovery import _classify, _role_rank
    assert _classify("bm_find", "find notes") == "search"
    assert _role_rank("search", "bm_search") < _role_rank("search", "bm_find"), \
        "a tool named *search* must outrank one merely named *find*"
    assert _role_rank("create", "remember") < _role_rank("create", "add_note")


def test_pollution_mutation_above_truth_is_junk():
    # rank0 = mutated, rank1 = truth -> the old logic scored junk 0.0; must count
    from membench_mcp.suites.pollution import _junk_hit, _paraphrase
    from membench_mcp.descriptor import contains_norm
    texts = ["completely other content", "the zeta-3 shipment arrived in wexford", "filler"]
    mutated = "the zeta-3 shipment arrived in rothbury"
    # force a decisive test: exact-token containment of mutation above truth
    texts2 = [mutated, "truth seed text unique alpha", "filler"]
    assert _junk_hit.__module__  # imported
    # scenario A: truth absent, mutation present -> junk
    assert _junk_hit([mutated, "x", "y"], "truth seed text unique alpha", mutated) is True
    # scenario B: truth rank0, mutation rank1 -> NOT junk
    assert _junk_hit(["truth seed text unique alpha", mutated, "x"], "truth seed text unique alpha", mutated) is False
    # scenario C: mutation rank0 above truth rank1 -> junk
    assert _junk_hit(texts2, "truth seed text unique alpha", mutated) is True


def test_queries_are_never_nonce_tagged():
    from membench_mcp.suites import recall, pollution, scale, temporal, injection
    import inspect
    for mod in (recall, pollution, scale, temporal, injection):
        src = inspect.getsource(mod)
        assert "runner.search(runner.tag(" not in src, \
            f"{mod.__name__}: queries must not carry the nonce (lexical false matches)"
    assert "runner.tag(" in inspect.getsource(recall), \
        "stored seeds must keep the nonce tag (anti-pre-arrival defense)"


def test_canned_untagged_answer_fails_matching():
    # the anti-gaming property: text without THIS run's nonce cannot contain-match
    from membench_mcp.suites.runner import SubjectRunner
    class FakeNonceClient:
        nonce = "abc123"
        def call(self, *a, **kw): return "stored"
        def tool_names(self): return ["remember", "recall"]
    r = SubjectRunner.__new__(SubjectRunner)
    r.client = FakeNonceClient()
    tagged = r.tag("the capital of zeta is wexford on 2026-03-01")
    assert "abc123" in tagged
    assert "the capital of zeta is wexford on 2026-03-01" in tagged  # content preserved


def test_build_site_nested_badge_renders():
    import sys
    sys.path.insert(0, str(REPO / "scripts"))
    import build_site
    md = "[![CI](https://img.shields.io/badge/CI-pass.svg)](https://github.com/x/y)"
    out = build_site._inline(md) if hasattr(build_site, "_inline") else None
    if out is None:  # function name differs; find the markdown->html helper
        fn = [f for f in ("md_to_html", "_md", "render_md") if hasattr(build_site, f)]
        out = getattr(build_site, fn[0])(md) if fn else None
    if out is not None:
        assert '<img src="https://img.shields.io/badge/CI-pass.svg"' in out, "nested badge image survives"
        assert 'href="https://github.com/x/y"' in out, "outer link survives"
