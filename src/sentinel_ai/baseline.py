import argparse
import json
from pathlib import Path

from sentinel_ai.detection import detect
from sentinel_ai.events import SecurityEvent


def evaluate(events_path: Path, truth_path: Path) -> dict[str, object]:
    events = [
        SecurityEvent.model_validate_json(line)
        for line in events_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    by_id = {str(e.event_id): e for e in events}
    if len(by_id) != len(events):
        raise ValueError("Duplicate event IDs")
    results = []
    for scenario in json.loads(truth_path.read_text(encoding="utf-8")):
        result = detect([by_id[i] for i in scenario["event_ids"]])
        results.append(
            {
                "scenario": scenario["scenario_id"],
                "expected": scenario["classification"],
                "predicted": result.classification,
            }
        )
    return {
        "results": results,
        "correct": sum(r["expected"] == r["predicted"] for r in results),
        "total": len(results),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("events", type=Path)
    parser.add_argument("truth", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.events, args.truth), indent=2))
