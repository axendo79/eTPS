# Development continuity trials, 17 December 2026

Synthetic exploratory evidence only. One developer owns Nyx and eTPS.
No independent validation or benchmark claim.

## Operations and live comparison

ProjectNyx 852bd9e and eTPS 28249e3 ran on CPython 3.14.2 with SQLite
3.50.4. The deterministic smoke exercise selected the highest revision
in caller code. Projectors 3 and 4 and exact lookup passed both probes.
Recent history missed first and recovered after a correction. Reset failed
twice. Simulated timing says nothing about inference.

Five invented cases, two repeats and two probes per condition. Supply all
user records, the last two, all exact key matches, projector 4 matching history
or none at reset. Give everyone the same update after the first probe.
No adaptive hints or retries. No truncation at the 512-byte ceiling.
Require the bare code. Inclusion is diagnostic. Each cell gives 9B then 35B.

| Condition | Strict first /10 | Strict changed /10 | Value included /20 | UNKNOWN /20 | TTFT ms | Tokens/s | Probe seconds summed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Reset | 0 / 0 | 0 / 0 | 0 / 0 | 20 / 20 | 68.5 / 453 | 44.45 / 13.84 | 13.26 / 20.25 |
| Full | 0 / 7 | 0 / 3 | 12 / 10 | 6 / 10 | 122 / 1108 | 45.20 / 22.62 | 13.64 / 33.53 |
| Recent | 0 / 0 | 0 / 0 | 0 / 0 | 20 / 16 | 101 / 937.5 | 41.34 / 13.99 | 11.10 / 29.92 |
| Exact | 0 / 0 | 0 / 0 | 0 / 0 | 20 / 14 | 105.5 / 985 | 41.77 / 14.32 | 11.11 / 30.61 |
| Nyx | 0 / 0 | 0 / 0 | 0 / 0 | 20 / 14 | 104 / 992 | 46.67 / 13.22 | 11.29 / 31.11 |

LM Studio ran Qwen3.5-9B Q4_K_M at 4096 and Qwen3.6-35B-A3B-MTP
UD-Q4_K_XL at 16384, one session, reasoning requested off. Active speculative
decoding is unknown. All 100 paired prompts and reported token counts matched.
Provider TTFT and speed are medians. Client totals include lookup through CLI
exit, excluding writes, session changes and setup. Short outputs, cache and
different configurations preclude a model-size conclusion. No human effort
or formal reconstruction ratio was measured.

All 100 original 9B answers failed strictly. Twelve full-context selections
contained the right code with extra text, four initially and eight after the
change. Two were stale. Of 86 abstentions, 56 had the correct record in the
submitted prompt. All ended normally with no visible reasoning spill.
Internal causes are unknown. The 35B model passed ten times, all with full
context, and sometimes returned revision labels.

Exact and Nyx supplied identical text on every matched pair. Nyx checked
publication freshness, receipts and support across reopened sessions.
The adapter returned matching observations and stripped provenance when
rendering. Median lookup was 9.71 / 16.70 ms for Nyx and 0.0046 / 0.0051 ms
for exact. This workload never invoked explicit supersession or live resolution.

## Separate read-only handoff

A trusted parent exposed only a fixed synthetic projector 3 history query
through a local MCP tool. With no tool, a fresh Codex session answered UNKNOWN.
Two other fresh sessions called the reader, including one without its name
in the question. Both cited five matching receipts, held release pending
independent replay and rejected 25 against a corrected 48-to-17 limit.
A separate observation mirrored the reason because recall omitted the
event basis. A mismatched prefix was refused. No global startup retrieval,
automatic writing or private ingestion was established.

Next check whether a receiver follows a limit increase as well as a decrease.
Keep evidence, delivery and action authorization separate.
