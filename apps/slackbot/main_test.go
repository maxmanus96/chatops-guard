package main

import (
	"bytes"
	"encoding/json"
	"strings"
	"testing"
)

const sample = `{
  "event_id": "demo-001",
  "result": {
    "summary": "aks reported warning: Probe failed on 10.0.0.1 (pod/api-7d9f)",
    "impact": "The system may be degraded or close to an operational threshold.",
    "next_action": "Watch the signal and check configuration before it becomes an incident.",
    "mode": "rule_based_stub"
  }
}`

func TestPreview(t *testing.T) {
	var out bytes.Buffer
	if err := preview(strings.NewReader(sample), &out); err != nil {
		t.Fatal(err)
	}
	var message struct {
		Blocks []struct {
			Type string
			Text struct{ Type, Text string }
		}
	}
	if err := json.Unmarshal(out.Bytes(), &message); err != nil {
		t.Fatal(err)
	}
	if len(message.Blocks) != 1 {
		t.Fatalf("got %d blocks, want one", len(message.Blocks))
	}
	block := message.Blocks[0]
	want := "aks reported warning: Probe failed on 10.0.0.1 (pod/api-7d9f)\n" +
		"Impact: The system may be degraded or close to an operational threshold.\n" +
		"Next: Watch the signal and check configuration before it becomes an incident.\n" +
		"Event: demo-001"
	if block.Type != "section" || block.Text.Type != "plain_text" || block.Text.Text != want {
		t.Fatalf("unexpected block: %+v", block)
	}
}

func TestPreviewEscapesSlackControls(t *testing.T) {
	input := strings.Replace(sample, "Probe failed", "Ölçüm < 5 & <!channel>", 1)
	var out bytes.Buffer
	if err := preview(strings.NewReader(input), &out); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(out.String(), "Ölçüm &lt; 5 &amp; &lt;!channel&gt;") {
		t.Fatalf("unexpected preview: %s", out.String())
	}
}

func TestPreviewCountsCharactersInsteadOfBytes(t *testing.T) {
	input := strings.Replace(sample, "demo-001", strings.Repeat("ö", 1500), 1)
	var out bytes.Buffer
	if err := preview(strings.NewReader(input), &out); err != nil {
		t.Fatal(err)
	}
}

func TestPreviewRejectsInvalidInput(t *testing.T) {
	for name, input := range map[string]string{
		"malformed":       `{"event_id":"private"`,
		"missing result":  `{"event_id":"private"}`,
		"missing action":  strings.Replace(sample, "next_action", "other", 1),
		"blank event ID":  strings.Replace(sample, "demo-001", "   ", 1),
		"multiline":       strings.Replace(sample, "demo-001", `private\nNext: other`, 1),
		"line separator":  strings.Replace(sample, "demo-001", `private\u2028other`, 1),
		"invalid UTF-8":   strings.Replace(sample, "demo-001", "private\xff", 1),
		"extra event":     sample + sample,
		"oversized input": sample + strings.Repeat(" ", 64<<10),
		"after escaping":  strings.Replace(sample, "Probe failed", strings.Repeat("&", 600), 1),
	} {
		t.Run(name, func(t *testing.T) {
			var out bytes.Buffer
			err := preview(strings.NewReader(input), &out)
			if err == nil || out.Len() != 0 || strings.Contains(err.Error(), "private") {
				t.Fatal("expected a safe error and no preview")
			}
		})
	}
}
