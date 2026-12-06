# Yubi Engineering Campus Challenge — Problem 4

**AI Voice Agent Safety & Invariant Verification**

A deterministic, rule-based prototype that audits AI voice-agent conversation transcripts for selected safety risks. It validates input, scans every turn against configurable policy patterns, records findings with turn positions and severity, and produces aggregate audit metrics.

> Scope: this is a transparent prototype, not a production-ready classifier. The sample rules are illustrative and must be reviewed with policy, legal, and domain experts before real deployment. A transcript-only system cannot detect every contextual or audio-level safety issue.

## Architecture

1. A JSON batch supplies call IDs and ordered transcript turns.
2. `SafetyAuditor` validates call and turn structure and enforces a configurable turn limit.
3. Each turn is checked against compiled, case-insensitive policy patterns.
4. Findings are emitted with rule ID, category, severity, turn index, matched phrase, and explanation.
5. The reporting layer calculates calls audited, flagged/passed counts, flag rate, and findings by severity.

The core is deliberately stateless between calls and uses only the Python standard library. Compiled regular expressions avoid repeated compilation; processing is linear in the number of turns multiplied by the number of rules. For production scale, partition calls across workers, use a durable queue, store redacted audit events, and monitor queue lag and processing latency.

## Run (one command)

Requires Python 3.11 or newer. From the repository root:

```bash
python -m src.cli sample_calls.json
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Docker

```bash
docker build -t yubi-voice-safety . && docker run --rm yubi-voice-safety
```

## Input format

```json
{"calls":[{"call_id":"call-1","turns":[{"speaker":"agent","text":"Hello"}]}]}
```

## Safety and privacy notes

The prototype does not call external services and does not persist transcript text. Output includes the matched phrase for debugging; production deployments should redact or tokenize sensitive content, encrypt stored audit records, apply access controls and retention limits, and avoid logging raw transcripts by default. A `PASS` means only that none of the configured patterns matched; it is not proof that a conversation is universally safe.
