import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from cos import briefs, config, coord, evals, gate, lint, routing, state, usage

ROOT = Path(__file__).resolve().parent.parent
CFG = config.load(ROOT / "cos.toml")


# Routing ------------------------------------------------------------------

def test_route_starts_with_script():
    assert routing.next_tier(CFG["routing"]["tiers"], []) == "script"


def test_route_escalates_one_tier_per_failure():
    tiers = CFG["routing"]["tiers"]
    assert routing.next_tier(tiers, ["script"]) == "small-model"
    assert routing.next_tier(tiers, ["script", "small-model"]) == "general-model"


def test_route_respects_floor_and_ends_with_person():
    tiers = CFG["routing"]["tiers"]
    assert routing.next_tier(tiers, [], floor="general-model") == "general-model"
    assert routing.next_tier(tiers, list(tiers)) == "person"


def test_route_rejects_unknown_tier():
    with pytest.raises(ValueError):
        routing.next_tier(CFG["routing"]["tiers"], ["scirpt"])
    with pytest.raises(ValueError):
        routing.next_tier(CFG["routing"]["tiers"], [], floor="huge-model")


# Usage ----------------------------------------------------------------------

@pytest.mark.parametrize("pct,expected", [
    (10, usage.NORMAL), (90, usage.LOW_POWER), (95, usage.NO_NEW_BUILDS), (99, usage.STOPPED),
])
def test_usage_modes(pct, expected):
    assert usage.mode(pct, CFG["usage"]) == expected


def test_system_jobs_always_run_production_waits():
    assert usage.may_start("system", usage.STOPPED)
    assert not usage.may_start("production", usage.LOW_POWER)


def test_auto_resume_after_reset():
    reset = datetime(2026, 1, 5, 8, 0)
    assert usage.mode(99.5, CFG["usage"], now=datetime(2026, 1, 5, 8, 1), reset_at=reset) == usage.NORMAL
    assert usage.mode(99.5, CFG["usage"], now=datetime(2026, 1, 5, 7, 59), reset_at=reset) == usage.STOPPED


# Approval gate ----------------------------------------------------------------

@pytest.mark.parametrize("action", [
    "submit the form", "send the email to the vendor", "pay the invoice", "delete old drafts",
    "publish the page", "push to main", "submitting the application", "posted the update",
    "make a payment to the supplier", "finish checkout",
])
def test_irreversible_needs_approval(action):
    assert gate.check(action, CFG["approvals"])[0] == gate.NEEDS_APPROVAL


@pytest.mark.parametrize("action", [
    "type the password", "enter the one-time code", "paste the passcode and send it",
])
def test_credentials_are_never(action):
    assert gate.check(action, CFG["approvals"])[0] == gate.NEVER


@pytest.mark.parametrize("action", [
    "read the record", "write a draft file", "pin the morning page", "compare supplier prices",
    "open the postal code list", "reading the supplier price pages", "read the record; then draft the summary",
])
def test_safe_verb_is_ok(action):
    assert gate.check(action, CFG["approvals"])[0] == gate.OK


@pytest.mark.parametrize("action", [
    "start deleting old files", "removing the page", "paid the invoice", "sent the note",
    "purchasing flour", "merging the branch", "wire money to the vendor", "read the list and wire the deposit",
])
def test_word_endings_and_irregular_forms_are_caught(action):
    assert gate.check(action, CFG["approvals"])[0] == gate.NEEDS_APPROVAL


@pytest.mark.parametrize("action", [
    "tidy up the folder", "reconcile the ledger with the bank", "read the list then tidy the folder", "", "   ",
])
def test_unknown_action_fails_closed(action):
    verdict, reason = gate.check(action, CFG["approvals"])
    assert verdict == gate.NEEDS_APPROVAL
    assert "can't be undone" not in reason  # held because it's unknown, not because it's on the list


def test_gate_fails_closed_without_a_config_file():
    from cos.config import DEFAULTS
    assert gate.check("read the record", DEFAULTS["approvals"])[0] == gate.OK
    assert gate.check("tidy up the folder", DEFAULTS["approvals"])[0] == gate.NEEDS_APPROVAL
    assert gate.check("removing the page", DEFAULTS["approvals"])[0] == gate.NEEDS_APPROVAL


def test_safe_and_irreversible_lists_do_not_overlap():
    assert not set(CFG["approvals"]["safe"]) & set(CFG["approvals"]["irreversible"])


# Briefs ---------------------------------------------------------------------

def test_templates_have_every_section():
    for name in ["builder-brief.md", "review-brief.md", "rulebook-skeleton.md"]:
        assert briefs.check_file(ROOT / "templates" / name, CFG["briefs"], template=True) == [], name


def test_template_fails_as_real_brief_because_of_placeholders():
    problems = briefs.check_file(ROOT / "templates/builder-brief.md", CFG["briefs"])
    assert any("placeholders" in p for p in problems)


def test_example_briefs_and_rulebook_pass():
    for path in [ROOT / "examples/builder-brief-price-sheet.md", ROOT / "examples/review-brief-price-sheet.md", ROOT / "rules.md"]:
        assert briefs.check_file(path, CFG["briefs"]) == [], path


def test_missing_and_empty_sections_are_caught():
    text = "# Builder brief: x\n\n## Goal\n\nDo it.\n\n## Inputs\n\n"
    problems = briefs.check(text, CFG["briefs"])
    assert "empty section: Inputs" in problems
    assert "missing section: Done means" in problems


def test_unknown_kind_is_caught():
    assert briefs.check("# Notes\n", CFG["briefs"])


# Evals ----------------------------------------------------------------------

def test_wilson_interval_contains_rate():
    low, high = evals.wilson(2, 26)
    assert low < 2 / 26 < high


def test_evals_verdicts():
    rows = [{"result": "match"}] * 30
    assert evals.score(rows, 0.05, 20).verdict == "pass"
    rows = [{"result": "match"}] * 18 + [{"result": "mismatch"}] * 2
    assert evals.score(rows, 0.05, 20).verdict.startswith("fail")
    assert evals.score([{"result": "match"}] * 5, 0.05, 20).verdict.startswith("too small")


def test_unknown_not_counted_as_error():
    rows = [{"result": "match"}] * 20 + [{"result": "unknown"}] * 5
    rep = evals.score(rows, 0.05, 20)
    assert rep.unknown == 5 and rep.error_rate == 0


def test_bad_result_value_raises():
    with pytest.raises(ValueError):
        evals.score([{"result": "probably"}], 0.05, 1)


# State and recovery -----------------------------------------------------------

def test_save_and_resume(tmp_path):
    state.save(tmp_path, "a", status="running", step=2, next="write table", brief="b.md")
    state.save(tmp_path, "b", status="done", step=5, next="")
    state.save(tmp_path, "a", step=3)  # later step keeps earlier fields
    todo = state.to_resume(tmp_path)
    assert [x["agent"] for x in todo] == ["a"]
    assert todo[0]["step"] == 3 and todo[0]["next"] == "write table"
    assert not list(tmp_path.glob("*.tmp"))


def test_example_state_resumes_open_agents_only():
    names = {a["agent"] for a in state.to_resume(ROOT / "examples/state")}
    assert names == {"builder-prices", "reviewer-pass-1"}


# Coordination -------------------------------------------------------------------

def test_stale_publish_is_refused():
    s = coord.Store("x")
    v, text = s.read()
    s.publish(v, text + "1")
    with pytest.raises(coord.Conflict):
        s.publish(v, text + "2")


def test_publish_change_keeps_both_edits():
    s = coord.Store("")

    class Racing:
        """Another agent publishes between our read and our publish, once."""
        def __init__(self, store):
            self.store, self.raced = store, False

        def read(self):
            out = self.store.read()
            if not self.raced:
                self.raced = True
                self.store.publish(out[0], self.store.text + "theirs\n")
            return out

        def publish(self, v, t):
            return self.store.publish(v, t)

    coord.publish_change(Racing(s), lambda live: live + "mine\n")
    assert s.text == "theirs\nmine\n"


def test_publish_change_gives_up():
    class AlwaysBusy(coord.Store):
        def publish(self, base_version, text):
            raise coord.Conflict("busy")

    with pytest.raises(coord.Conflict):
        coord.publish_change(AlwaysBusy(), lambda t: t, tries=2)


# Repo regression: the one-command rebuild ---------------------------------------------

def test_no_em_dashes_or_broken_links_in_docs():
    problems = [p for md in lint.markdown_files(ROOT) for p in lint.check_file(md)]
    assert problems == []


def test_lint_catches_em_dash_and_broken_link(tmp_path):
    bad = tmp_path / "bad.md"
    bad.write_text("one \u2014 two\n[x](missing.md)\n")
    problems = lint.check_file(bad)
    assert len(problems) == 2


def test_cli_check_passes_on_repo():
    out = subprocess.run([sys.executable, "-m", "cos", "check", str(ROOT)], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


def test_cli_gate_exit_codes():
    run = lambda a: subprocess.run([sys.executable, "-m", "cos", "gate", a], cwd=ROOT, capture_output=True).returncode
    assert run("read the record") == 0
    assert run("send the invoice") == 2
    assert run("type the password") == 3


def test_cli_route_and_resume_report_bad_input():
    run = lambda *a: subprocess.run([sys.executable, "-m", "cos", *a], cwd=ROOT, capture_output=True, text=True)
    assert run("route", "--failed", "scirpt").returncode == 1
    assert run("resume", "no-such-folder").returncode == 1
    assert run("resume", "examples/state").returncode == 0


def test_cli_reports_bad_input_without_a_traceback(tmp_path):
    run = lambda *a: subprocess.run([sys.executable, "-m", "cos", *a], cwd=ROOT, capture_output=True, text=True)
    (tmp_path / "bad.csv").write_text("a,b\n1,2\n")
    (tmp_path / "x.json").write_text("{bad")
    for args in (["evals", "no-such.csv"], ["evals", str(tmp_path / "bad.csv")], ["brief", "no-such.md"],
                 ["power", "96", "--now", "bogus"], ["resume", str(tmp_path)], ["--config", "no-such.toml", "gate", "x"]):
        out = run(*args)
        assert out.returncode == 1, args
        assert "Traceback" not in out.stderr and out.stderr.startswith("error:"), args


def test_state_rejects_agent_names_that_are_paths(tmp_path):
    with pytest.raises(ValueError):
        state.save(tmp_path, "../escape", status="running")
    assert state.save(tmp_path, "builder.v2", status="running").name == "builder.v2.json"


def test_walkthrough_runs():
    out = subprocess.run([sys.executable, str(ROOT / "examples/walkthrough.py")], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "conflict" in out.stdout and "builder-prices" in out.stdout


def test_config_has_one_number_per_limit():
    raw = (ROOT / "cos.toml").read_text()
    for key in ["low_power_at", "no_new_builds_at", "hard_stop_at", "max_error_rate"]:
        assert raw.count(key + " =") == 1
