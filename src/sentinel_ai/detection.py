from collections import defaultdict
from datetime import timedelta
from typing import Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import BaseModel, ConfigDict, Field

from sentinel_ai.events import SecurityEvent


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    incident_id: UUID
    rule: Literal["brute_force", "password_spray", "network_burst"]
    technique: str | None
    evidence_ids: tuple[UUID, ...] = Field(min_length=1)


class Assessment(BaseModel):
    classification: Literal["suspicious", "likely_benign", "inconclusive"]
    findings: list[Finding]


def detect(events: list[SecurityEvent]) -> Assessment:
    """Evaluate bounded, structured telemetry; never interpret message instructions."""
    if len(events) > 1000 or len({e.event_id for e in events}) != len(events):
        raise ValueError("Expected at most 1000 unique events")
    groups: dict[tuple[str, str, str], list[SecurityEvent]] = defaultdict(list)
    for event in sorted(events, key=lambda e: (e.timestamp, str(e.event_id))):
        if event.source_ip is None:
            continue
        ip = str(event.source_ip)
        if event.category == "authentication" and event.action == "login":
            if event.outcome == "failure" and event.username:
                groups[("brute_force", ip, event.host + "\0" + event.username)].append(event)
                groups[("password_spray", ip, event.host)].append(event)
        elif event.category == "network" and event.outcome == "success":
            groups[("network_burst", ip, event.host)].append(event)
    findings: list[Finding] = []
    for (rule, _, _), group in sorted(groups.items()):
        for i, end in enumerate(group):
            window = [
                e for e in group[: i + 1] if end.timestamp - e.timestamp <= timedelta(minutes=5)
            ]
            if len(window) < 5:
                continue
            if rule == "password_spray" and len({e.username for e in window}) < 5:
                continue
            ids = tuple(e.event_id for e in window)
            if rule == "brute_force":
                finding = Finding(
                    incident_id=uuid5(NAMESPACE_URL, rule + str(ids)),
                    rule="brute_force",
                    technique="T1110.001",
                    evidence_ids=ids,
                )
            elif rule == "password_spray":
                finding = Finding(
                    incident_id=uuid5(NAMESPACE_URL, rule + str(ids)),
                    rule="password_spray",
                    technique="T1110.003",
                    evidence_ids=ids,
                )
            else:
                finding = Finding(
                    incident_id=uuid5(NAMESPACE_URL, rule + str(ids)),
                    rule="network_burst",
                    technique=None,
                    evidence_ids=ids,
                )
            findings.append(finding)
            break
    if findings:
        return Assessment(classification="suspicious", findings=findings)
    if not events or any(e.outcome == "unknown" or e.source_ip is None for e in events):
        return Assessment(classification="inconclusive", findings=[])
    return Assessment(classification="likely_benign", findings=[])
