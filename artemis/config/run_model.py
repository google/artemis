"""Model selection provided by the control plane for one worker process."""

import os
from functools import cache
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, SecretStr, model_validator


MODEL_ENV = "ARTEMIS_TASK_MODEL"
MODEL_KEY_ENV = "ARTEMIS_TASK_MODEL_KEY"


class RunModel(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    config_id: UUID
    revision: int = Field(ge=1)
    model_id: str = Field(min_length=1, max_length=200)
    api_schema: Literal["openai", "anthropic"]
    url: str = Field(min_length=1, max_length=2000)
    context_window: int = Field(ge=1024, le=10000000)
    thinking_effort: Literal["default", "none", "minimal", "low", "medium", "high", "xhigh", "max"]

    @model_validator(mode="after")
    def validate_endpoint(self):
        url = urlsplit(self.url)
        if (
            url.scheme not in {"http", "https"}
            or not url.hostname
            or url.username is not None
            or url.password is not None
            or url.query
            or url.fragment
            or any(c.isspace() or ord(c) < 32 for c in self.url)
            or "\\" in self.url
            or url.path.rstrip("/").endswith(("/chat/completions", "/messages", "/responses"))
        ):
            raise ValueError("Expected an HTTP(S) API base URL without credentials")
        incompatible = {"max"} if self.api_schema == "openai" else {"minimal", "xhigh"}
        if self.thinking_effort in incompatible:
            raise ValueError("Thinking effort is incompatible with the selected API schema")
        return self


@cache
def current_run_model() -> tuple[RunModel, SecretStr] | None:
    # Consume the credential before subprocesses (e.g. local test tools) inherit it.
    raw = os.environ.pop(MODEL_ENV, None)
    key = os.environ.pop(MODEL_KEY_ENV, "")
    return (RunModel.model_validate_json(raw), SecretStr(key)) if raw is not None else None
