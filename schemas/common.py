from pydantic import BaseModel
from enum import Enum


class Rarity(Enum):
    COMMON = 'COMMON'
    RARE = 'RARE'
    EPIC = 'EPIC'
    LEGENDARY = 'LEGENDARY'


class IterationEntry(BaseModel):
    index: int
    random_picks: int
    unique_picks: int
    scenes: dict[str, int] = {}


class LogEntry(BaseModel):
            
    event: str | None = None
    context: str | None = None
    count_found: int | None = None
    unique_progress: int | None = None
    count_random: int | None = None
    count_unique: int | None = None