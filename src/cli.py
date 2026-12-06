"""Command-line entry point: python -m src.cli sample_calls.json"""
import json
import sys
from pathlib import Path
from src.safety_auditor import SafetyAuditor, summary


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m src.cli <input.json>", file=sys.stderr)
        return 2
    try:
        payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        calls = payload["calls"]
        auditor = SafetyAuditor()
        results = auditor.audit_batch(calls)
        output = {"summary": summary(results), "results": [r.to_dict() for r in results]}
        print(json.dumps(output, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
