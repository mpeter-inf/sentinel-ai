import json
from pathlib import Path

from sentinel_ai.agent_core import MockGateway, Scope, investigate
from sentinel_ai.detection import detect
from sentinel_ai.events import SecurityEvent
from sentinel_ai.investigation import SearchRequest


class FixtureReader:
    def __init__(self, events: list[SecurityEvent]) -> None:
        self.events = events

    def search(self, request: SearchRequest) -> list[SecurityEvent]:
        return [e for e in self.events if request.start <= e.timestamp <= request.end]


def evaluate(root: Path) -> list[dict[str, str]]:
    events = [
        SecurityEvent.model_validate_json(line)
        for line in (root / "events.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    index = {str(e.event_id): e for e in events}
    results = []
    for scenario in json.loads((root / "ground_truth.json").read_text(encoding="utf-8")):
        sample = [index[i] for i in scenario["event_ids"]]
        scope = Scope(start=min(e.timestamp for e in sample), end=max(e.timestamp for e in sample))
        report = investigate(scope, FixtureReader(sample), MockGateway())
        results.append(
            {
                "scenario": scenario["scenario_id"],
                "expected": scenario["classification"],
                "baseline": detect(sample).classification,
                "agent": report.assessment.classification,
            }
        )
    return results


if __name__ == "__main__":
    print(json.dumps(evaluate(Path("data/synthetic")), indent=2))
