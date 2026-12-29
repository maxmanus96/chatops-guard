"""Handle one queue delivery using synchronous, caller-provided I/O."""

from collections.abc import Callable
from dataclasses import dataclass

from pydantic import ValidationError

from .event_grid import EventSummary, summarise_queue_message


@dataclass(frozen=True, repr=False)
class Delivery:
    """Decoded JSON and the acknowledgement bound to this delivery attempt."""

    payload: str | bytes
    acknowledge: Callable[[], None]


class InvalidDelivery(ValueError):
    """The message failed validation before reaching the summary store."""


def consume_one(
    receive: Callable[[], Delivery | None],
    save: Callable[[EventSummary], bool],
) -> bool:
    """Return False on an empty queue, True after acknowledgement.

    The store must confirm persistence with True and tolerate redelivery
    if acknowledgement fails. The caller owns retry and quarantine policy.
    """
    delivery = receive()
    if delivery is None:
        return False

    try:
        summary = summarise_queue_message(delivery.payload)
    except ValidationError:
        # A validation traceback can expose the original incident payload.
        raise InvalidDelivery("Invalid signal event in queue delivery") from None

    if save(summary) is not True:
        raise RuntimeError("Summary persistence was not confirmed")
    delivery.acknowledge()
    return True
