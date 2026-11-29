import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from sentinel_ai.events import SecurityEvent

SCENARIOS = (
    ("auth-burst", "authentication", "suspicious", ["failure"] * 6 + ["success"]),
    ("typing-errors", "authentication", "likely_benign", ["failure", "failure", "success"]),
    ("network-anomaly", "network", "suspicious", ["success"] * 5),
    ("maintenance", "endpoint", "likely_benign", ["success"] * 3),
    ("missing-context", "network", "inconclusive", ["unknown"]),
)


def generate(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    events = []
    truth = []
    for index, (name, category, label, outcomes) in enumerate(SCENARIOS):
        ids = []
        for i, outcome in enumerate(outcomes):
            event = SecurityEvent.model_validate(
                {
                    "event_id": uuid5(NAMESPACE_URL, f"sentinel-demo/{name}/{i}"),
                    "timestamp": datetime(2025, 1, 1, tzinfo=UTC)
                    + timedelta(hours=index, seconds=i * 10),
                    "category": category,
                    "action": "login" if category == "authentication" else "activity",
                    "outcome": outcome,
                    "host": f"lab-{index}.example.test",
                    "source_ip": f"192.0.2.{index + 1}",
                    "username": "demo-user",
                    "message": "Synthetic telemetry",
                }
            )
            events.append(event.model_dump_json())
            ids.append(str(event.event_id))
        truth.append({"scenario_id": name, "classification": label, "event_ids": ids})
    (output / "events.jsonl").write_text("\n".join(events) + "\n", encoding="utf-8")
    (output / "ground_truth.json").write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    generate(parser.parse_args().output)
