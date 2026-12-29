"""Replay a decoded Event Grid signal without contacting Azure."""

import sys
from typing import Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    Field,
    TypeAdapter,
    ValidationError,
    field_validator,
)

from .models import Signal, SummaryResponse
from .service import summarise_signal


class SignalEvent(BaseModel):
    id: str = Field(pattern=r"\S")
    subject: str = Field(pattern=r"\S")
    event_type: Literal["ChatOpsGuard.SignalRaised"] = Field(alias="eventType")
    event_time: AwareDatetime = Field(alias="eventTime")
    data_version: Literal["1.0"] = Field(alias="dataVersion")
    metadata_version: Literal["1"] = Field(default="1", alias="metadataVersion")
    data: Signal

    @field_validator("event_time", mode="before")
    @classmethod
    def require_timestamp_text(cls, value: object) -> str:
        # AwareDatetime also accepts Unix seconds, even in a numeric string.
        if not isinstance(value, str) or "T" not in value.upper():
            raise ValueError("eventTime must be an ISO 8601 date and time")
        return value


class EventSummary(BaseModel):
    event_id: str
    result: SummaryResponse


# A one-element tuple rejects empty or multi-event arrays before processing.
_MESSAGE = TypeAdapter(SignalEvent | tuple[SignalEvent])


def summarise_queue_message(payload: str | bytes) -> EventSummary:
    delivery = _MESSAGE.validate_json(payload)
    event = delivery[0] if isinstance(delivery, tuple) else delivery
    return EventSummary(
        event_id=event.id,
        result=SummaryResponse(**summarise_signal(event.data.model_dump())),
    )


if __name__ == "__main__":
    try:
        summary = summarise_queue_message(sys.stdin.buffer.read())
    except ValidationError:
        # Validation errors can include the original incident payload.
        raise SystemExit(
            "Expected one valid ChatOpsGuard.SignalRaised v1.0 event."
        ) from None
    print(summary.model_dump_json())
