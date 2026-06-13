from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


SENTENCE_BRICKS = [
    "Consequently,",
    "However, the evidence suggests",
    "From another perspective,",
    "This illustrates",
    "A significant consequence was",
    "The relationship between",
    "Therefore,",
    "In contrast,",
    "The central idea is",
    "This connects to",
]


DEFAULT_MICRO_QUESTS = [
    {
        "title": "The Hook",
        "prompt": "Choose the macro-theme that best organizes this text.",
        "options": ["Trade networks", "Random animal facts", "One person's diary"],
        "answer": "Trade networks",
        "node": "European Demand",
        "victory_title": "Assistant Ecologist",
    },
    {
        "title": "Active Interaction",
        "prompt": "Which branch best explains why beaver hunting increased?",
        "options": ["Fashion demand in Europe", "The weather changed", "Canada had no rivers"],
        "answer": "Fashion demand in Europe",
        "node": "Beaver Hunting",
        "victory_title": "Pattern Cartographer",
    },
    {
        "title": "Evidence Lock",
        "prompt": "Pick the phrase that turns a detail into a cause-and-effect argument.",
        "options": ["A significant consequence was", "Once upon a time", "I like this"],
        "answer": "A significant consequence was",
        "node": "Consequences",
        "victory_title": "Logic Pilot",
    },
]


DEFAULT_MIND_MAP_NODES = [
    "European Demand",
    "Beaver Hunting",
    "Indigenous Trade",
    "French-British Rivalry",
    "Consequences",
]


def build_default_learning_plan(source_text: str = "") -> Dict[str, object]:
    source_hint = source_text.strip().splitlines()[0][:70] if source_text.strip() else "New learning source"
    return {
        "source_title": source_hint,
        "mission_question": "What is the central idea, and how do the details connect?",
        "summary_training": [
            "Name the topic in one short phrase.",
            "Find three important details.",
            "Turn those details into one cause-and-effect sentence.",
        ],
        "mind_map_root": "Central Idea",
        "mind_map_nodes": DEFAULT_MIND_MAP_NODES,
        "logic_frame": [
            "Topic",
            "Cause",
            "Evidence",
            "Consequence",
            "Perspective",
        ],
        "visual_prompt": "Imagine the content as a route map: each fact should connect to a bigger idea.",
        "micro_quests": DEFAULT_MICRO_QUESTS,
    }


@dataclass
class LearningState:
    phase: int = 1
    correct_streak: int = 0
    unlocked_nodes: List[str] = field(default_factory=list)
    quest_index: int = 0
    assembled_text: str = ""
    last_victory: str = ""
    learning_plan: Dict[str, object] = field(default_factory=build_default_learning_plan)

    def current_quest(self) -> Dict[str, object]:
        quests = self.learning_plan.get("micro_quests", DEFAULT_MICRO_QUESTS)
        if not isinstance(quests, list) or not quests:
            quests = DEFAULT_MICRO_QUESTS
        return quests[self.quest_index % len(quests)]

    def reset_for_new_source(self, learning_plan: Dict[str, object]) -> None:
        self.correct_streak = 0
        self.unlocked_nodes = []
        self.quest_index = 0
        self.last_victory = ""
        self.learning_plan = learning_plan

    def register_answer(self, selected: str) -> bool:
        quest = self.current_quest()
        is_correct = selected == quest["answer"]

        if is_correct:
            self.correct_streak += 1
            node = str(quest["node"])
            if node not in self.unlocked_nodes:
                self.unlocked_nodes.append(node)
            self.last_victory = str(quest["victory_title"])
            self.quest_index += 1

            if self.correct_streak >= 3:
                self.phase = min(3, self.phase + 1)
                self.correct_streak = 0
        else:
            self.correct_streak = 0
            self.last_victory = ""

        return is_correct

    def add_brick(self, brick: str) -> None:
        spacer = "" if not self.assembled_text else " "
        self.assembled_text = f"{self.assembled_text}{spacer}{brick}".strip()


def phase_label(phase: int) -> str:
    labels = {
        1: "Phase 1: Voice + Sentence Bricks",
        2: "Phase 2: Hybrid Assist",
        3: "Phase 3: Text-Only Code-Mode",
    }
    return labels.get(phase, labels[1])
