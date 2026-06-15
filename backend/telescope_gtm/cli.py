from __future__ import annotations

import json
import sys

from telescope_gtm.pipeline.runner import run_materialization


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    command = argv[0] if argv else "materialize"
    if command != "materialize":
        print("Usage: python -m telescope_gtm.cli materialize")
        return 2

    result = run_materialization()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
