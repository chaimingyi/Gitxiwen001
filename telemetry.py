from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict


@dataclass
class ParentTelemetry:
    academic_challenge: str = "Canadian Social Studies schema gap"
    athletic_achievement: str = "Ontario Swimming Championships qualifier"
    emotional_status: str = "steady"

    def to_payload(self) -> Dict[str, str]:
        return asdict(self)


def build_adaptation_profile(telemetry: ParentTelemetry) -> Dict[str, object]:
    status = telemetry.emotional_status.lower()
    tired_flags = ("tired", "unmotivated", "overloaded", "frustrated", "anxious", "sad")

    reduced_density = any(flag in status for flag in tired_flags)
    drama_mode = reduced_density or "bored" in status

    return {
        "text_density": "reduced_30_percent" if reduced_density else "standard",
        "tone": "high-engagement drama-mode" if drama_mode else "sharp, warm cosmic observer",
        "pacing": "shorter turns with more choice" if reduced_density else "confident Socratic pace",
        "schema_bridge": "Use Canada-China analogies when institutions, geography, or history appear.",
        "pride_protection": "Preserve elite-athlete identity; frame help as tactical coaching.",
    }
