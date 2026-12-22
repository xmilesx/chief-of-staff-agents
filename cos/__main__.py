"""Command line: python3 -m cos <command>

  check [ROOT]           one-command rebuild check: lint, rulebook, templates,
                         example briefs, example evals. Add --tests to run pytest too.
  brief FILE...          check briefs (add --template for files with <placeholders>)
  gate "ACTION"          may an agent do this alone? (exit 0 ok, 2 needs a yes, 3 never)
  route --failed T,...   which tier runs next
  power PERCENT          which mode the system runs in. --reset is the next reset
                         as of when PERCENT was read, --now the time now (ISO)
  evals FILE.csv         spot-check error rate
  resume FOLDER          agents to resume after a restart
"""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from . import briefs, config, evals, gate, lint, routing, state, usage


def cmd_check(args, cfg) -> int:
    root = Path(args.root).resolve()
    problems: list[str] = []
    for md in lint.markdown_files(root):
        problems += lint.check_file(md)
    rulebook = root / "rules.md"
    if rulebook.exists():
        problems += [f"rules.md: {p}" for p in briefs.check_file(rulebook, cfg["briefs"])]
    else:
        problems.append("rules.md is missing: every agent needs one rulebook")
    for tpl in sorted((root / "templates").glob("*-brief.md")) + sorted((root / "templates").glob("rulebook*.md")):
        problems += [f"{tpl.name}: {p}" for p in briefs.check_file(tpl, cfg["briefs"], template=True)]
    for brief in sorted((root / "examples").glob("*-brief*.md")):
        problems += [f"{brief.name}: {p}" for p in briefs.check_file(brief, cfg["briefs"])]
    for csv_file in sorted((root / "examples").glob("*.csv")):
        try:
            evals.score_file(csv_file, cfg["evals"]["max_error_rate"], 1)
        except (ValueError, KeyError) as err:
            problems.append(f"{csv_file.name}: {err}")
    for p in problems:
        print("FAIL", p)
    status = 1 if problems else 0
    print(f"check: {'fail' if status else 'pass'} ({len(problems)} problems)")
    if args.tests and status == 0:
        if importlib.util.find_spec("pytest") is None:
            print("tests: pytest isn't installed. Run: python3 -m pip install pytest")
            return 1
        status = subprocess.call([sys.executable, "-m", "pytest", "-q", str(root / "tests")])
    return status


def cmd_brief(args, cfg) -> int:
    worst = 0
    for f in args.files:
        problems = briefs.check_file(Path(f), cfg["briefs"], template=args.template)
        print(f"{f}: {'pass' if not problems else 'fail'}")
        for p in problems:
            print("  -", p)
        worst = worst or (1 if problems else 0)
    return worst


def cmd_gate(args, cfg) -> int:
    verdict, reason = gate.check(args.action, cfg["approvals"])
    print(f"{verdict}: {reason}")
    return {gate.OK: 0, gate.NEEDS_APPROVAL: 2, gate.NEVER: 3}[verdict]


def cmd_route(args, cfg) -> int:
    failed = [t.strip() for t in (args.failed or "").split(",") if t.strip()]
    try:
        print(routing.next_tier(cfg["routing"]["tiers"], failed, args.floor))
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


def cmd_power(args, cfg) -> int:
    now = datetime.fromisoformat(args.now) if args.now else None
    reset = datetime.fromisoformat(args.reset) if args.reset else None
    m = usage.mode(args.percent, cfg["usage"], now, reset)
    print(m)
    print(f"  system jobs: {'run' if usage.may_start('system', m) else 'wait'}")
    print(f"  production jobs: {'run' if usage.may_start('production', m) else 'wait'}")
    return 0


def cmd_evals(args, cfg) -> int:
    rep = evals.score_file(Path(args.file), cfg["evals"]["max_error_rate"], cfg["evals"]["min_sample"])
    print("\n".join(rep.lines()))
    return 0 if rep.verdict == "pass" else 1


def cmd_resume(args, cfg) -> int:
    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"error: no state folder at {folder}", file=sys.stderr)
        return 1
    agents = state.to_resume(folder)
    if not agents:
        print("nothing to resume")
    for a in agents:
        print(f"{a['agent']}: {a.get('status')} at step {a.get('step', '?')}; next: {a.get('next', '?')} (brief: {a.get('brief', '?')})")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m cos", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="path to cos.toml (default: nearest one above the current folder)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check"); p.add_argument("root", nargs="?", default="."); p.add_argument("--tests", action="store_true"); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("brief"); p.add_argument("files", nargs="+"); p.add_argument("--template", action="store_true"); p.set_defaults(fn=cmd_brief)
    p = sub.add_parser("gate"); p.add_argument("action"); p.set_defaults(fn=cmd_gate)
    p = sub.add_parser("route"); p.add_argument("--failed"); p.add_argument("--floor"); p.set_defaults(fn=cmd_route)
    p = sub.add_parser("power"); p.add_argument("percent", type=float); p.add_argument("--now"); p.add_argument("--reset"); p.set_defaults(fn=cmd_power)
    p = sub.add_parser("evals"); p.add_argument("file"); p.set_defaults(fn=cmd_evals)
    p = sub.add_parser("resume"); p.add_argument("folder"); p.set_defaults(fn=cmd_resume)

    args = ap.parse_args(argv)
    try:
        cfg = config.load(Path(args.config) if args.config else None)
        return args.fn(args, cfg)
    except FileNotFoundError as err:
        print(f"error: no such file: {err.filename}", file=sys.stderr)
    except KeyError as err:
        print(f"error: missing column or setting {err}", file=sys.stderr)
    except ValueError as err:  # bad dates, bad JSON, bad TOML, bad result values
        print(f"error: {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
