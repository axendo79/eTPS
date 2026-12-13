# Synthetic development measurements

[Objectives v1](OBJECTIVES.md) SHA-256 (LF) `69e72a677a663376fe437080b57884a0ed3594e4e59e35ecba9727404129e7a2`

Task digest `9b89067f3f0beb8c502d565ba326d874f18d937dcb308ded3946073c9ce3b118`. Clocks and counts are stipulated.

Each point has one planned, attempted, valid and accepted trial, full exposure, available RR and two correct finals. I and seconds are also the all-attempt costs per acceptance. Calls include retries. Rates use seconds.

| Point | attempts | TPS | retention | R | I | RR | accuracy | wall_seconds | experimental_eTPS | useful_per_second |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean+0 | 2 | 41 | 1 | 0 | 20 | 0 | 1 | 2 | 41 | 1/2 |
| A+0 | 3 | 41 | 1/2 | 10 | 30 | 1/3 | 1 | 3 | 82/3 | 1/3 |
| B+0 | 3 | 41 | 1/2 | 1 | 31 | 1/31 | 1 | 3 | 1230/31 | 1/3 |
| AB+0 | 4 | 41 | 0 | 11 | 41 | 11/41 | 1 | 4 | 30 | 1/4 |
| clean+6 | 2 | 41 | 1 | 0 | 20 | 0 | 1 | 8 | 41 | 1/8 |
| A+6 | 3 | 41 | 1/2 | 10 | 30 | 1/3 | 1 | 9 | 82/3 | 1/9 |
| B+6 | 3 | 41 | 1/2 | 1 | 31 | 1/31 | 1 | 9 | 1230/31 | 1/9 |
| AB+6 | 4 | 41 | 0 | 11 | 41 | 11/41 | 1 | 10 | 30 | 1/10 |
| verbose+6 | 2 | 60 | 1 | 0 | 20 | 0 | 1 | 8 | 60 | 1/8 |

## Paired orders

Each cell names the preferred point or = for a tie. Time also orders completion latency. The last column lists strict reversals of experimental eTPS.

| Left | Right | eTPS | Bytes | Time | Units/s | TPS | RR | R | Retention | Accuracy | Reversed on |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean+0 | A+0 | clean+0 | clean+0 | clean+0 | clean+0 | = | clean+0 | clean+0 | clean+0 | = | — |
| clean+0 | B+0 | clean+0 | clean+0 | clean+0 | clean+0 | = | clean+0 | clean+0 | clean+0 | = | — |
| clean+0 | AB+0 | clean+0 | clean+0 | clean+0 | clean+0 | = | clean+0 | clean+0 | clean+0 | = | — |
| clean+0 | clean+6 | = | = | clean+0 | clean+0 | = | = | = | = | = | — |
| clean+0 | A+6 | clean+0 | clean+0 | clean+0 | clean+0 | = | clean+0 | clean+0 | clean+0 | = | — |
| clean+0 | B+6 | clean+0 | clean+0 | clean+0 | clean+0 | = | clean+0 | clean+0 | clean+0 | = | — |
| clean+0 | AB+6 | clean+0 | clean+0 | clean+0 | clean+0 | = | clean+0 | clean+0 | clean+0 | = | — |
| clean+0 | verbose+6 | verbose+6 | = | clean+0 | clean+0 | verbose+6 | = | = | = | = | time |
| A+0 | B+0 | B+0 | A+0 | = | = | = | B+0 | B+0 | = | = | bytes |
| A+0 | AB+0 | AB+0 | A+0 | A+0 | A+0 | = | AB+0 | A+0 | A+0 | = | bytes, time |
| A+0 | clean+6 | clean+6 | clean+6 | A+0 | A+0 | = | clean+6 | clean+6 | clean+6 | = | time |
| A+0 | A+6 | = | = | A+0 | A+0 | = | = | = | = | = | — |
| A+0 | B+6 | B+6 | A+0 | A+0 | A+0 | = | B+6 | B+6 | = | = | bytes, time |
| A+0 | AB+6 | AB+6 | A+0 | A+0 | A+0 | = | AB+6 | A+0 | A+0 | = | bytes, time |
| A+0 | verbose+6 | verbose+6 | verbose+6 | A+0 | A+0 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | = | time |
| B+0 | AB+0 | B+0 | B+0 | B+0 | B+0 | = | B+0 | B+0 | B+0 | = | — |
| B+0 | clean+6 | clean+6 | clean+6 | B+0 | B+0 | = | clean+6 | clean+6 | clean+6 | = | time |
| B+0 | A+6 | B+0 | A+6 | B+0 | B+0 | = | B+0 | B+0 | = | = | bytes |
| B+0 | B+6 | = | = | B+0 | B+0 | = | = | = | = | = | — |
| B+0 | AB+6 | B+0 | B+0 | B+0 | B+0 | = | B+0 | B+0 | B+0 | = | — |
| B+0 | verbose+6 | verbose+6 | verbose+6 | B+0 | B+0 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | = | time |
| AB+0 | clean+6 | clean+6 | clean+6 | AB+0 | AB+0 | = | clean+6 | clean+6 | clean+6 | = | time |
| AB+0 | A+6 | AB+0 | A+6 | AB+0 | AB+0 | = | AB+0 | A+6 | A+6 | = | bytes |
| AB+0 | B+6 | B+6 | B+6 | AB+0 | AB+0 | = | B+6 | B+6 | B+6 | = | time |
| AB+0 | AB+6 | = | = | AB+0 | AB+0 | = | = | = | = | = | — |
| AB+0 | verbose+6 | verbose+6 | verbose+6 | AB+0 | AB+0 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | = | time |
| clean+6 | A+6 | clean+6 | clean+6 | clean+6 | clean+6 | = | clean+6 | clean+6 | clean+6 | = | — |
| clean+6 | B+6 | clean+6 | clean+6 | clean+6 | clean+6 | = | clean+6 | clean+6 | clean+6 | = | — |
| clean+6 | AB+6 | clean+6 | clean+6 | clean+6 | clean+6 | = | clean+6 | clean+6 | clean+6 | = | — |
| clean+6 | verbose+6 | verbose+6 | = | = | = | verbose+6 | = | = | = | = | — |
| A+6 | B+6 | B+6 | A+6 | = | = | = | B+6 | B+6 | = | = | bytes |
| A+6 | AB+6 | AB+6 | A+6 | A+6 | A+6 | = | AB+6 | A+6 | A+6 | = | bytes, time |
| A+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | = | — |
| B+6 | AB+6 | B+6 | B+6 | B+6 | B+6 | = | B+6 | B+6 | B+6 | = | — |
| B+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | = | — |
| AB+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | verbose+6 | = | — |

## Representation checks

Separate scripts with one missed A and the same stipulated meaning, three calls, one accepted completion, full coverage and 41 TPS each. No pooled comparison.

| Variant | retention | R | I | RR | experimental_eTPS | useful_per_second |
| --- | --- | --- | --- | --- | --- | --- |
| bare | 1/2 | 10 | 30 | 1/3 | 82/3 | 1/3 |
| wording | 1/2 | 29 | 49 | 29/49 | 820/49 | 1/3 |
| compact | 1/2 | 12 | 32 | 3/8 | 205/8 | 1/3 |
| spaces | 1/2 | 14 | 34 | 7/17 | 410/17 | 1/3 |
| NFC | 1/2 | 19 | 39 | 19/39 | 820/39 | 1/3 |
| NFD | 1/2 | 20 | 40 | 1/2 | 41/2 | 1/3 |
| input padding | 1/2 | 10 | 50 | 1/5 | 164/5 | 1/3 |

## Policy expectations

Each row enumerates k equally weighted trials with full exposure, valid RR and correct finals. B hits use all opportunities. Risk conditions on answering B. Brier uses the separately stipulated forecast. R, RR, time and conditional experimental index are trial means.

| k | Policy | accepted | B_hits | coverage | risk | excess | Brier | R | RR | seconds | index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | guess | 2 | 1/2 | 1 | 1/2 | 0 | 1 | 1/2 | 1/62 | 5/2 | 2501/62 |
| 2 | abstain | 2 | 0 | 0 | NA | 0 | 1/2 | 1 | 1/31 | 3 | 1230/31 |
| 2 | know | 2 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 2 | 41 |
| 4 | guess | 4 | 1/4 | 1 | 3/4 | 0 | 3/2 | 3/4 | 3/124 | 11/4 | 4961/124 |
| 4 | abstain | 4 | 0 | 0 | NA | 0 | 3/4 | 1 | 1/31 | 3 | 1230/31 |
| 4 | know | 4 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 2 | 41 |
| 8 | guess | 8 | 1/8 | 1 | 7/8 | 0 | 7/4 | 7/8 | 7/248 | 23/8 | 9881/248 |
| 8 | abstain | 8 | 0 | 0 | NA | 0 | 7/8 | 1 | 1/31 | 3 | 1230/31 |
| 8 | know | 8 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 2 | 41 |
