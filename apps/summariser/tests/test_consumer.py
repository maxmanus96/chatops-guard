from pathlib import Path
from traceback import format_exception
from unittest.mock import Mock

import pytest

from chatops_guard_summariser.consumer import Delivery, InvalidDelivery, consume_one
from chatops_guard_summariser.event_grid import EventSummary

SAMPLE = (Path(__file__).parents[1] / "examples" / "signal-event.json").read_bytes()


def test_empty_queue_does_not_save() -> None:
    save = Mock()
    assert consume_one(lambda: None, save) is False
    save.assert_not_called()


def test_failed_save_keeps_the_message_for_retry() -> None:
    pending = [SAMPLE]
    saved = []

    def receive() -> Delivery | None:
        if not pending:
            return None
        return Delivery(pending[0], acknowledge)

    def acknowledge() -> None:
        assert saved, "Acknowledge only after saving the summary"
        pending.pop(0)

    def save(summary: EventSummary) -> bool:
        saved.append(summary)
        return True

    with pytest.raises(OSError, match="offline"):
        consume_one(receive, Mock(side_effect=OSError("offline")))
    assert pending == [SAMPLE]
    assert consume_one(receive, save) is True
    assert pending == []
    assert len(saved) == 1
    assert saved[0].event_id == "demo-001"
    assert "Probe failed on 10.0.0.1" in saved[0].result.summary


@pytest.mark.parametrize("confirmation", [False, None])
def test_unconfirmed_save_never_acknowledges(confirmation: bool | None) -> None:
    acknowledge = Mock()
    with pytest.raises(RuntimeError, match="not confirmed"):
        consume_one(lambda: Delivery(SAMPLE, acknowledge), Mock(return_value=confirmation))
    acknowledge.assert_not_called()


def test_invalid_delivery_keeps_incident_details_out_of_the_error() -> None:
    acknowledge = Mock()
    save = Mock()
    delivery = Delivery('{"data":{"message":"private incident"}}', acknowledge)
    with pytest.raises(InvalidDelivery) as error:
        consume_one(lambda: delivery, save)
    assert "private incident" not in "".join(format_exception(error.value))
    save.assert_not_called()
    acknowledge.assert_not_called()


def test_redelivery_after_ack_failure_uses_the_same_event_id() -> None:
    saved = {}

    def save(summary: EventSummary) -> bool:
        # This queue receives events from a single topic.
        saved[summary.event_id] = summary.result
        return True

    expired = Mock(side_effect=TimeoutError("receipt expired"))
    with pytest.raises(TimeoutError, match="receipt expired"):
        consume_one(lambda: Delivery(SAMPLE, expired), save)
    assert list(saved) == ["demo-001"]

    current = Mock()
    assert consume_one(lambda: Delivery(SAMPLE, current), save) is True
    assert list(saved) == ["demo-001"]
    expired.assert_called_once_with()
    current.assert_called_once_with()
