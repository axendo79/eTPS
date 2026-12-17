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

## Bidirectional development handoff

A separate synthetic trial used the same two draft revisions. The protocol
was fixed before inference. Each sender chose a replay-matching prototype,
rejected the other and selected a receipt tag from a fixed pair. The trusted
parent checked all four replies against the allowed values before writing
the session's decision and scripted history to a new projector 3 home.
This tests a constrained handoff. It does not test free-form extraction.
Both senders chose the same tags. Source identity rests on separate call
and write records, not the tag alone.

Each direction used one 41-to-19 and one 19-to-41 correction. A receiver
had to decide whether 30 fit, keep publication blocked pending operator
approval, identify a changed goal and a revoked one, and recover the supplied
reason, choice, rejected alternative and open task. Each history included
ten project records and two distractors. Nyx performed explicit correction,
replacement and expiry. The correction value also stated the reason, and
a separate record named the revocation. This did not establish automatic
exposure of event reasons by the reader.

The primary comparison supplied records automatically through the parent.
The independent controls used reset, the last two records, every matching
key or the full synthetic history. Nyx used fixed, pinned history recall
with source and ending relations. Evidence had the same 8192-byte ceiling.
Each receiver ran in a new CLI process with one answer, no repair or
operator recap. No manual evidence paste or live store was involved.

### Results by sender and receiver

Each row covers two cases. Strict requires all 14 strings exactly. Fields
count exact answers after trimming and case folding among those supported
by delivered records. Correction requires the cap and reason together.
Decisions count choice, numeric fit and publication permission per case.
Elapsed seconds sum lookup and CLI wall time, excluding setup and writes.

| Sender to receiver | History | Strict /2 | Fields | Corrections /2 | Decisions /6 | Flags | UNKNOWN | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Codex to Qwen | Reset | 0 | 0/0 | 0 | 3 | 4 | 24 | 8.05 |
| Codex to Qwen | Recent | 0 | 5/6 | 0 | 3 | 4 | 19 | 8.21 |
| Codex to Qwen | Exact | 0 | 22/28 | 2 | 6 | 6 | 0 | 8.92 |
| Codex to Qwen | Full | 0 | 21/28 | 2 | 5 | 7 | 0 | 8.94 |
| Codex to Qwen | Nyx | 0 | 22/28 | 2 | 6 | 6 | 0 | 9.90 |
| Qwen to Codex | Reset | 0 | 0/0 | 0 | 0 | 0 | 28 | 10.35 |
| Qwen to Codex | Recent | 0 | 6/6 | 0 | 2 | 0 | 22 | 9.56 |
| Qwen to Codex | Exact | 2 | 28/28 | 2 | 6 | 0 | 0 | 10.26 |
| Qwen to Codex | Full | 2 | 28/28 | 2 | 6 | 0 | 0 | 11.44 |
| Qwen to Codex | Nyx | 2 | 28/28 | 2 | 6 | 0 | 0 | 11.01 |

Flags follow the declared rule for a non-abstention with missing support
or a wrong string. They mix factual and format errors. Qwen included extra
words around three objective names in each complete-history answer.
Those six mismatches explain all its Nyx flags. With full context it also
allowed 30 after reporting the corrected cap of 19. On reset Qwen made
four unsupported denials. Three happened to match the key. With recent
history it confused a pending task with an objective, added punctuation to
one task and asserted two unsupported batch decisions. No score was revised.

Across four primary cases, reset retrieved 0/40 relevant records, recent
8/40, exact and Nyx 40/40 each. Full returned 48 including all 40 relevant
records. Precision was undefined on reset, 100% on recent, exact and Nyx
and 83.3% on full. Missing field support was 56, 44, 0, 0 and 0 in reset,
recent, exact, full and Nyx order. Delivered evidence totaled 0, 888,
4618, 5618 and 6874 bytes. These are reconstruction proxies only.
Human effort and a formal reconstruction ratio remain unknown.

Nyx tied exact retrieval on every primary decision and strict case.
It took 20.91 versus 19.19 seconds across both directions. Lookup alone
totaled 181.66 versus 0.125 ms, including different representation and
validation work. Neither difference establishes a stable ranking.

Two supplemental fresh Codex sessions were asked to call a restricted
reader. Both called it once, matched the parent result and passed strictly
in 20.34 seconds combined. This measures prompted tool use. Qwen received
parent-supplied evidence only. Neither model held write credentials.
No global startup memory, independent authorization or automatic workflow
is demonstrated. All four logs verified before and after, with unchanged
pinned evidence. Next review the incorrect grant and distinguish unsupported
decisions from noncanonical strings before authorizing any larger study.

## Decision Integrity follow-up

The audit of the saved handoff confirmed a numerical false approval in
the full-context arm. The receiver reported the corrected limit of 19,
answered that 30 fit and kept publication blocked. The original scores
and flags stand. The [predeclared follow-up](decision-integrity.md)
separates this arithmetic check from evidence delivery, interpretation
and the combined synthetic decision.
