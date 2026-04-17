from __future__ import annotations

from enum import StrEnum


class IngestionStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"


class ExpansionMode(StrEnum):
    DIALOGUE = "dialogue"
    BACKSTORY = "backstory"
    INNER_MONOLOGUE = "inner_monologue"
    INTERACTION = "interaction"
    SCENE_WRITING = "scene_writing"
    FREE = "free"
