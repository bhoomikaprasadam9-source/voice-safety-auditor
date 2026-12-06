# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [Enter your full name exactly as registered with your college]  
**Institution & Roll Identifier:** VIT-AP University | 23BCB7257  
**GitHub Repository Link:** [Add repository URL after publishing]  
**Target Commit Hash:** [Add exact commit SHA after final commit]

## 1. Problem Definition
Autonomous voice agents can produce unsafe, misleading, or policy-violating responses. The challenge is to continuously audit conversations at a target scale of 100,000 calls per day and identify potential safety breaches in a consistent, measurable way.

## 2. Solution Approach with Use Case
The prototype accepts batches of calls represented as ordered transcript turns. It validates each record, scans each turn against configurable safety rules, flags matches with severity and turn index, and produces an aggregate report. Example categories include credential requests, sensitive payment-card data, unsafe medical claims, guaranteed financial returns, and privacy disclosures. The rules are illustrative and require policy-owner validation.

A deterministic rules baseline was selected over an external LLM classifier to keep execution reproducible, low-cost, explainable, and independent of network availability. The trade-off is reduced ability to understand context, paraphrases, sarcasm, and audio tone.

## 3. User Interface Design
The current deliverable is a command-line prototype with JSON input and structured JSON output. A dashboard can be added later for reviewer queues, trend analysis, and rule management.

## 4. System Architecture & Technical Approach
The system has input validation, a compiled-rule detection engine, structured finding generation, and aggregate reporting modules. It uses Python dataclasses for typed records, tuples for immutable rule/finding collections, and compiled regular expressions for repeated matching. Processing cost is approximately O(T × R), where T is the number of transcript turns and R is the number of configured rules; memory use is O(F), where F is the number of findings returned for a batch.

## 5. Invariants, Concurrency & Edge Conditions
The implementation enforces non-empty call IDs, string transcript text, a configurable maximum number of turns per call, stable turn indices, and deterministic results for identical input and rules. Tests cover safe calls, sensitive-data flags, case-insensitive matching, multiple turns, malformed turns, empty IDs, turn-limit enforcement, and batch summaries. The core has no shared mutable state and can be run in independent worker processes. This prototype does not claim complete contextual safety detection.

## 6. Empirical Benchmarks & Performance Metrics
Run the included unit tests and sample JSON command to verify behavior. No production throughput or latency claim is made. A deployment benchmark should report p50/p95/p99 latency and calls per second on a stated CPU, memory limit, Python version, rule count, and representative transcript distribution. The target of 100,000 calls/day averages approximately 1.16 calls/second, but peak traffic must be load-tested separately.

## 7. Trade-Off Analysis & Scalability Limits
Compiled regex rules provide predictable local execution but can miss semantic violations and may require careful pattern review. At 10× throughput, the likely bottlenecks are parsing, transcript size, and rule evaluation. Proposed remediation: bounded batches, queue-based ingestion, horizontal worker scaling, rule-set versioning, metrics, and a separate contextual classifier with human review for uncertain/high-impact cases. Privacy controls should redact sensitive text and apply retention limits.

## 8. AI Assistance Audit Log
AI assistance: ChatGPT was used to help design the prototype structure, draft documentation, and generate an initial implementation for review. The implementation was checked against explicit invariants and automated tests. An initial naive substring-matching approach can incorrectly flag fragments inside unrelated words; the final implementation uses case-insensitive regular-expression word boundaries for the configured terms. All rules remain illustrative and require domain review.
