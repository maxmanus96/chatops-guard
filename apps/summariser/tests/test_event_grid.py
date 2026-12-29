import json
import subprocess
import sys
from pathlib import Path
from unittest import TestCase

from pydantic import ValidationError

from chatops_guard_summariser.event_grid import summarise_queue_message

EXAMPLE = Path(__file__).parents[1] / "examples" / "signal-event.json"


class EventGridTest(TestCase):
    def test_decoded_event_and_singleton_delivery_produce_the_same_summary(self) -> None:
        message = EXAMPLE.read_bytes()
        result = summarise_queue_message(message)

        self.assertEqual(result.event_id, "demo-001")
        self.assertEqual(
            result.result.summary,
            "aks reported warning: Probe failed on 10.0.0.1 (pod/api-7d9f)",
        )
        self.assertEqual(result, summarise_queue_message(f"[{message.decode()}]"))

    def test_never_silently_drops_events_from_a_batch(self) -> None:
        event = json.loads(EXAMPLE.read_bytes())
        for batch in ([], [event, {**event, "id": "demo-002"}]):
            with self.subTest(count=len(batch)), self.assertRaises(ValidationError):
                summarise_queue_message(json.dumps(batch))

    def test_rejects_an_invalid_envelope_or_signal(self) -> None:
        event = json.loads(EXAMPLE.read_bytes())
        for change in (
            {"id": " "},
            {"eventType": "Unrelated.Event"},
            {"eventTime": "2026-12-29T01:00:00"},
            {"eventTime": "1789000000"},
            {"eventTime": 1789000000},
            {"dataVersion": "2.0"},
            {"metadataVersion": "2"},
            {"data": {"source": "aks"}},
            {"data": {**event["data"], "severity": "unknown"}},
        ):
            with self.subTest(change=change):
                with self.assertRaises(ValidationError):
                    summarise_queue_message(json.dumps({**event, **change}))

    def test_cli_rejects_bad_input_without_echoing_incident_details(self) -> None:
        run = subprocess.run(
            [sys.executable, "-m", "chatops_guard_summariser.event_grid"],
            input=b'{"data": {"message": "private incident details"}}',
            capture_output=True,
            timeout=10,
        )
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, b"")
        self.assertIn(b"Expected one valid", run.stderr)
        self.assertNotIn(b"private incident details", run.stderr)
