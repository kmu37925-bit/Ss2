"""Validate Ss2's chosen configuration contract, not Codex runtime behavior."""
from pathlib import Path
import tomllib
import sys

EXPECTED = {"web_design", "frontend", "backend", "database", "qa", "security", "performance", "seo", "auto_fix", "release"}
ROOT = Path(__file__).resolve().parents[1]

def validate(root):
    errors = []
    def read(path):
        try:
            return tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"{path.name}: {exc}")
            return {}
    config = read(root / ".codex/config.toml")
    if set(config) != {"agents"} or config.get("agents") != {"enabled": True, "max_concurrent_threads_per_session": 4}:
        errors.append("Expected the exact bounded agents configuration")
    seen = set()
    paths = list((root / ".codex/agents").glob("*.toml"))
    if len(paths) != len(EXPECTED):
        errors.append("Expected exactly ten role files")
    for path in paths:
        data = read(path)
        if set(data) != {"name", "description", "developer_instructions"}:
            errors.append(f"{path.name}: unexpected or absent keys")
        if any(not isinstance(data.get(k), str) or not data[k].strip() for k in ("name", "description", "developer_instructions")):
            errors.append(f"{path.name}: missing nonempty string value")
            continue
        name = data["name"]
        if name != path.stem or name in seen:
            errors.append(f"{path.name}: role mismatch or duplicate")
        seen.add(name)
        if "Do not merge, deploy, publish" not in data["developer_instructions"]:
            errors.append(f"{path.name}: missing release constraint")
    if seen != EXPECTED:
        errors.append("Role set mismatch")
    try:
        lead = (root / "AGENTS.md").read_text(encoding="utf-8")
        for name in EXPECTED:
            if f"`{name}`" not in lead:
                errors.append(f"Lead missing role: {name}")
        if "explicit owner approval" not in lead:
            errors.append("Lead missing approval gate")
    except OSError as exc:
        errors.append(str(exc))
    return errors

if __name__ == "__main__":
    errors = validate(ROOT)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        raise SystemExit(1)
    print("PASS: ten role definitions, agent settings and lead references")
