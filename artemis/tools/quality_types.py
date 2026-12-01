"""Validated wire response from node-local quality workers."""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, model_validator


class QualityEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: str = Field(max_length=80)
    start_seconds: FiniteFloat = Field(ge=0)
    end_seconds: FiniteFloat = Field(ge=0)
    score: FiniteFloat | None = Field(default=None, ge=0, le=1)

    @model_validator(mode="after")
    def ordered(self):
        if self.end_seconds < self.start_seconds:
            raise ValueError("Invalid event interval")
        return self


class DetectorResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    detector: Literal["FrameGuard", "AudioGuard"]
    status: Literal["completed", "inconclusive"]
    model_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    policy: Literal["advisory", "enforced"]
    checks: list[str] = Field(min_length=1, max_length=10)
    events: list[QualityEvent] = Field(max_length=300)
    reason: str = Field(max_length=600)
    sample_interval_seconds: FiniteFloat | None = Field(default=None, gt=0)
    analyzed_seconds: FiniteFloat = Field(ge=0)
    threshold: FiniteFloat | None = Field(default=None, ge=0, le=1)
