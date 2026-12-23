"""Source checkout entry point; packaged experiment is commonwealth.exit_experiment."""
import json
from commonwealth.exit_experiment import report
if __name__ == "__main__":
    result = report()
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["unexpected_mismatches"]))
