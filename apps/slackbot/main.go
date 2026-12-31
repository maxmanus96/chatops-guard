// Command slackbot previews one summariser replay as Slack Block Kit JSON.
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"strings"
	"unicode/utf8"
)

const (
	maxInputBytes   = 64 << 10
	maxSectionChars = 3000
)

// Read only the fields displayed in the preview.
type eventSummary struct {
	EventID string `json:"event_id"`
	Result  struct {
		Summary    string `json:"summary"`
		Impact     string `json:"impact"`
		NextAction string `json:"next_action"`
	} `json:"result"`
}

var escapeSlack = strings.NewReplacer("&", "&amp;", "<", "&lt;", ">", "&gt;")

func preview(in io.Reader, out io.Writer) error {
	// Read one extra byte so a valid prefix cannot hide an oversized input.
	data, err := io.ReadAll(io.LimitReader(in, maxInputBytes+1))
	if err != nil || len(data) > maxInputBytes {
		return errors.New("could not read a replay of at most 64 KiB")
	}
	var event eventSummary
	if !utf8.Valid(data) || json.Unmarshal(data, &event) != nil {
		return errors.New("expected one UTF-8 JSON replay")
	}

	r := event.Result
	for _, field := range []string{r.Summary, r.Impact, r.NextAction, event.EventID} {
		if strings.TrimSpace(field) == "" || strings.ContainsAny(field, "\r\n\v\f\u0085\u2028\u2029") {
			return errors.New("expected a non-empty single line for each replay field")
		}
	}
	text := fmt.Sprintf("%s\nImpact: %s\nNext: %s\nEvent: %s", r.Summary, r.Impact, r.NextAction, event.EventID)
	text = escapeSlack.Replace(text)
	if utf8.RuneCountInString(text) > maxSectionChars {
		return errors.New("escaped text exceeds Slack's 3000-character section limit")
	}

	encoder := json.NewEncoder(out)
	encoder.SetEscapeHTML(false) // Keep Slack entities readable in the JSON preview.
	return encoder.Encode(map[string]any{
		"blocks": []map[string]any{{
			"type": "section",
			"text": map[string]string{"type": "plain_text", "text": text},
		}},
	})
}

func main() {
	if err := preview(os.Stdin, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
