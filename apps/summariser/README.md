# ChatOps Guard Summariser

Minimal FastAPI service for turning raw ChatOps, AKS, or Azure signals into a
short operator-facing summary.

This is intentionally a rule-based skeleton first. Azure OpenAI, LangChain,
Event Grid subscriptions, queues, and Slack delivery are later slices.

## API

- `GET /healthz`: liveness check for CI, containers, and Kubernetes probes.
- `POST /summarise`: accepts one signal and returns a first-pass summary,
  impact, and next action.

Example request:

```json
{
  "source": "aks",
  "severity": "warning",
  "title": "Readiness probe failures",
  "message": "Pod api-7d9f failed readiness probe 12 times in namespace dev",
  "resource": "pod/api-7d9f"
}
```

## Replay a queue message offline

From the repository root with the service installed, run the sample through
the same rules as `POST /summarise`. This command needs no Azure credentials.

```bash
python -m chatops_guard_summariser.event_grid < apps/summariser/examples/signal-event.json
```

The output pairs `event_id` (`demo-001`) with a `result` whose summary is
`aks reported warning: Probe failed on 10.0.0.1 (pod/api-7d9f)`.

For [#27](https://github.com/maxmanus96/chatops-guard/issues/27), the example
uses the [Event Grid schema](https://learn.microsoft.com/azure/event-grid/event-schema)
with a project-defined `ChatOpsGuard.SignalRaised` event, `dataVersion` set to
`1.0`, and the existing signal fields under `data`. Supply decoded JSON as a
single event or a one-element array. Invalid input and larger batches fail
without printing the payload.

### Try a failed save and redelivery

`consumer.consume_one(receive, save)` handles at most one decoded delivery.
It returns `False` for an empty queue. It calls that delivery's acknowledgement
only after `save` returns `True`. The callbacks run synchronously and must raise
on I/O errors. An invalid event raises `InvalidDelivery` before any save.

Run the in-memory queue tests from the repository root with the test dependencies
installed. They include a failed write followed by a successful retry.

```bash
python -m pytest -q apps/summariser/tests/test_consumer.py
```

If acknowledgement fails after a successful write, the same event can arrive
again. For a queue bound to one known topic, a store can use that topic and
`event_id` as a unique key. Transport decoding, retry limits, quarantine and
persistent storage remain outside this example. No queue or subscription is created.

## Local Test

```bash
PYTHONPATH=apps/summariser/src pytest apps/summariser/tests
```

## Container Build

From the host setup used for this project:

```bash
flatpak-spawn --host podman build --format docker -t chatops-guard/summariser:local apps/summariser
```

`--format docker` keeps Docker-style image metadata such as `HEALTHCHECK`
available when building with Podman.
