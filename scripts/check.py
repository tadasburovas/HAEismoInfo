"""Fast, quiet repo checks. Prints only problems plus a one-line summary.

    python scripts/check.py            # static checks (+ ruff if installed)
    python scripts/check.py --tests    # also pytest (failures only); fails if
                                       # ruff or pytest cannot be run

Uses .venv's interpreter for ruff/pytest when present.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_MANIFEST = {
    "domain",
    "name",
    "codeowners",
    "config_flow",
    "documentation",
    "integration_type",
    "iot_class",
    "issue_tracker",
    "requirements",
    "version",
}
problems: list[str] = []
warnings: list[str] = []


def skipped(message: str) -> None:
    """Report a check that could not run: a failure if --tests asked for it."""
    (problems if "--tests" in sys.argv else warnings).append(message)


def keys(obj: object, prefix: str = "") -> set[str]:
    if not isinstance(obj, dict):
        return {prefix}
    return set().union(*(keys(v, f"{prefix}.{k}" if prefix else k) for k, v in obj.items()))


def load(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        problems.append(f"{path.relative_to(ROOT)}: {err}")
        return None


def python() -> str:
    for cand in (ROOT / ".venv/Scripts/python.exe", ROOT / ".venv/bin/python"):
        if cand.exists():
            return str(cand)
    return sys.executable


def has_module(py: str, mod: str) -> bool:
    return (
        subprocess.run([py, "-c", f"import {mod}"], capture_output=True, check=False).returncode
        == 0
    )


def check_component(comp: Path) -> None:
    domain = comp.name
    manifest = load(comp / "manifest.json") or {}
    if missing := REQUIRED_MANIFEST - manifest.keys():
        problems.append(f"manifest.json missing {sorted(missing)}")
    if manifest.get("domain") != domain:
        problems.append(f"manifest domain {manifest.get('domain')!r} != folder {domain!r}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        problems.append(f"manifest version {manifest.get('version')!r} is not X.Y.Z")

    strings = load(comp / "strings.json")
    if strings is not None:
        en = load(comp / "translations/en.json")
        if en is not None and en != strings:
            problems.append("translations/en.json differs from strings.json (keep identical)")
        want = keys(strings)
        for tr in sorted((comp / "translations").glob("*.json")):
            if tr.name == "en.json" or (data := load(tr)) is None:
                continue
            have = keys(data)
            if miss := sorted(want - have):
                problems.append(f"{tr.name} missing {len(miss)} keys, e.g. {miss[:3]}")
            if extra := sorted(have - want):
                problems.append(f"{tr.name} has {len(extra)} stale keys, e.g. {extra[:3]}")

        entity_keys = {k for p in strings.get("entity", {}).values() for k in p}
        exc_keys = set(strings.get("exceptions", {})) | set(strings.get("issues", {}))

        def flow_keys(kind: str) -> set[str]:
            return {k for sec in ("config", "options") for k in strings.get(sec, {}).get(kind, {})}

        code = "\n".join(p.read_text(encoding="utf-8") for p in comp.glob("*.py"))
        for k in sorted(set(re.findall(r'translation_key="(\w+)"', code))):
            if k not in entity_keys and k not in exc_keys:
                problems.append(
                    f'translation_key="{k}" not in strings.json entity/exceptions/issues'
                )
        for k in sorted(set(re.findall(r'errors\["base"\] = "(\w+)"|"base": "(\w+)"', code))):
            k = next(x for x in k if x)
            if k not in flow_keys("error"):
                problems.append(f'flow error "{k}" not in strings.json config/options.error')
        for k in sorted(set(re.findall(r'async_abort\(reason="(\w+)"|reason="(\w+)"', code))):
            k = next(x for x in k if x)
            if k not in flow_keys("abort"):
                problems.append(f'abort reason "{k}" not in strings.json config/options.abort')

    if not (comp / "brand/icon.png").exists():
        warnings.append("brand/icon.png missing (tools/make_brand.py)")
    if "TODO" in (comp / "api.py").read_text(encoding="utf-8"):
        warnings.append("api.py still has TODOs")


def run(cmd: list[str], label: str, tail: int = 40) -> None:
    env = dict(os.environ)
    if sys.platform == "win32":  # HA's test harness needs these shims on Windows
        shim = str(ROOT / "scripts" / "winshim")
        env["PYTHONPATH"] = os.pathsep.join(filter(None, [shim, env.get("PYTHONPATH")]))
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, check=False, text=True, env=env)
    if r.returncode:
        out = (r.stdout + r.stderr).strip().splitlines()
        problems.append(f"{label} failed:\n    " + "\n    ".join(out[-tail:]))


def main() -> None:
    comps = [p for p in (ROOT / "custom_components").iterdir() if p.is_dir()]
    if len(comps) != 1:
        problems.append(f"expected one integration in custom_components/, found {comps}")
    for comp in comps:
        check_component(comp)
    if (hacs := load(ROOT / "hacs.json")) is not None and "name" not in hacs:
        problems.append("hacs.json has no name")

    py = python()
    if has_module(py, "ruff"):
        run([py, "-m", "ruff", "check", "--quiet", "--output-format=concise", "."], "ruff")
    elif shutil.which("ruff"):
        run(["ruff", "check", "--quiet", "--output-format=concise", "."], "ruff")
    else:
        skipped("ruff not installed, NOT run - see /ha-test setup")
    if "--tests" in sys.argv:
        if not (ROOT / "tests").is_dir():
            skipped("no tests/ directory - nothing to run")
        elif has_module(py, "pytest_homeassistant_custom_component"):
            run(
                [
                    py,
                    "-m",
                    "pytest",
                    "-q",
                    "--no-header",
                    "-p",
                    "no:cacheprovider",
                    "--tb=short",
                    "-W",
                    "ignore::pytest.PytestAssertRewriteWarning",
                    "-x",
                    "tests",
                ],
                "pytest",
                tail=60,
            )
        else:
            skipped(
                "tests NOT run: pytest-homeassistant-custom-component missing - see /ha-test setup"
            )

    for w in warnings:
        print(f"warn: {w}")
    for p in problems:
        print(f"FAIL: {p}")
    print("check: OK" if not problems else f"check: {len(problems)} problem(s)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
