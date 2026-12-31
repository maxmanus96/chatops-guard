# Preview a Slack alert offline

This first slice of [#22](https://github.com/maxmanus96/chatops-guard/issues/22)
turns one [summariser replay](../summariser/README.md#replay-a-queue-message-offline)
into a Slack Block Kit preview. It writes JSON to stdout and makes no network
requests. No Slack app, channel, token or Azure resource is needed.

From the repository root, use Go 1.26+ and Python 3.12+ with the summariser
installed in your active environment.

```bash
python -m chatops_guard_summariser.event_grid < apps/summariser/examples/signal-event.json |
  go -C apps/slackbot run .
```

Look for one `plain_text` section with the probe failure, impact, next action
and `Event: demo-001`. The output contains incident details. Use synthetic data
when sharing a preview.

The command reads up to 64 KiB of UTF-8 JSON. It needs `event_id` and the
`summary`, `impact` and `next_action` fields under `result`, each on one
non-empty line. A bare HTTP response lacks this event envelope. The preview
[escapes Slack control characters](https://docs.slack.dev/messaging/formatting-message-text/#escaping-text)
and rejects text beyond the [3,000-character section limit](https://docs.slack.dev/reference/block-kit/blocks/section-block/)
after escaping. Invalid input exits with an error without echoing the payload.

The Go tests use only the standard library and run independently of Python.

```bash
go -C apps/slackbot test ./...
```
