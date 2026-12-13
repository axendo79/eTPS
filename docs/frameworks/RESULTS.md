# Synthetic framework comparisons

Each row measures four scheduled tasks of one type. All four were attempted, valid and fully observed. Clocks are synthetic. Durations are in milliseconds. G reports verified tasks per second. NA denotes an undefined ratio.

The last column compares the row with direct on the [selected objectives](README.md). Left prefers the row, right prefers direct. No pooling across workflows.

## Software

| Policy | TPS | First hits | Final hits | Accepted | Action hits | Late | Verified | G | Order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 1/3 | tie |
| redundant | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 5/27 | right |
| retrieval | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 5/17 | right |
| blind | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/201 | right |
| confident | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/201 | right |
| defer | 40 | 0 | 4 | 4 | 4 | 0 | 4 | 20/113 | right |
| selective | 40 | 2 | 4 | 4 | 4 | 0 | 4 | 8/35 | right |
| stale | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | right |
| fast-fault | 200 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | tradeoff |
| late | 40 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | right |
| mixed | 40 | 2 | 3 | 3 | 4 | 0 | 3 | 30/173 | right |
| revised | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 4/19 | right |

| Policy | I | R | interventions | human_ms | rework_tokens | rerun_ms | context_tokens | retrieved_tokens | retrieval_ms | elapsed_ms | ms/accepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 756 | 0 | 0 | 0 | 0 | 0 | 10240 | 0 | 0 | 12000 | 3000 |
| redundant | 756 | 0 | 0 | 0 | 0 | 0 | 11264 | 1024 | 9600 | 21600 | 5400 |
| retrieval | 756 | 0 | 0 | 0 | 0 | 0 | 11264 | 1024 | 1600 | 13600 | 3400 |
| blind | 804 | 18 | 3 | 5100 | 120 | 0 | 11968 | 0 | 0 | 20100 | 5025 |
| confident | 804 | 18 | 3 | 5100 | 120 | 0 | 11968 | 0 | 0 | 20100 | 5025 |
| defer | 820 | 24 | 4 | 6600 | 160 | 0 | 12544 | 0 | 0 | 22600 | 5650 |
| selective | 788 | 12 | 2 | 3500 | 80 | 0 | 11392 | 0 | 0 | 17500 | 4375 |
| stale | 820 | 24 | 4 | 6600 | 160 | 0 | 12544 | 0 | 0 | 22600 | NA |
| fast-fault | 756 | 0 | 0 | 0 | 0 | 0 | 10240 | 0 | 0 | 5600 | 1400 |
| late | 756 | 0 | 0 | 0 | 0 | 0 | 10240 | 0 | 0 | 54000 | 13500 |
| mixed | 788 | 12 | 2 | 3300 | 80 | 0 | 11392 | 0 | 0 | 17300 | 17300/3 |
| revised | 756 | 0 | 4 | 4000 | 0 | 3000 | 10240 | 0 | 0 | 19000 | 4750 |

Pairwise orders against G over the same 66 pairs. Ties are counted separately.

| Baseline | Agree | Reverse | One tie | Both tie | Unavailable |
| --- | --- | --- | --- | --- | --- |
| TPS | 0 | 9 | 55 | 2 | 0 |
| acceptance | 17 | 2 | 45 | 2 | 0 |
| first hits | 29 | 17 | 18 | 2 | 0 |
| less input | 29 | 17 | 18 | 2 | 0 |
| less labor | 31 | 21 | 12 | 2 | 0 |
| less time | 46 | 15 | 4 | 1 | 0 |

## Research

| Policy | TPS | First hits | Final hits | Accepted | Action hits | Late | Verified | G | Order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 1/3 | tie |
| redundant | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 5/27 | right |
| retrieval | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 5/17 | right |
| blind | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/201 | right |
| confident | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/201 | right |
| defer | 40 | 0 | 4 | 4 | 4 | 0 | 4 | 20/113 | right |
| selective | 40 | 2 | 4 | 4 | 4 | 0 | 4 | 8/35 | right |
| stale | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | right |
| fast-fault | 200 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | tradeoff |
| late | 40 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | right |
| mixed | 40 | 2 | 3 | 3 | 4 | 0 | 3 | 30/173 | right |
| revised | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 4/19 | right |

| Policy | I | R | interventions | human_ms | rework_tokens | rerun_ms | context_tokens | retrieved_tokens | retrieval_ms | elapsed_ms | ms/accepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 1000 | 0 | 0 | 0 | 0 | 0 | 10240 | 0 | 0 | 12000 | 3000 |
| redundant | 1000 | 0 | 0 | 0 | 0 | 0 | 11264 | 1024 | 9600 | 21600 | 5400 |
| retrieval | 1000 | 0 | 0 | 0 | 0 | 0 | 11264 | 1024 | 1600 | 13600 | 3400 |
| blind | 1042 | 12 | 3 | 5100 | 120 | 0 | 11968 | 0 | 0 | 20100 | 5025 |
| confident | 1042 | 12 | 3 | 5100 | 120 | 0 | 11968 | 0 | 0 | 20100 | 5025 |
| defer | 1056 | 16 | 4 | 6600 | 160 | 0 | 12544 | 0 | 0 | 22600 | 5650 |
| selective | 1028 | 8 | 2 | 3500 | 80 | 0 | 11392 | 0 | 0 | 17500 | 4375 |
| stale | 1056 | 16 | 4 | 6600 | 160 | 0 | 12544 | 0 | 0 | 22600 | NA |
| fast-fault | 1000 | 0 | 0 | 0 | 0 | 0 | 10240 | 0 | 0 | 5600 | 1400 |
| late | 1000 | 0 | 0 | 0 | 0 | 0 | 10240 | 0 | 0 | 54000 | 13500 |
| mixed | 1028 | 8 | 2 | 3300 | 80 | 0 | 11392 | 0 | 0 | 17300 | 17300/3 |
| revised | 1000 | 0 | 4 | 4000 | 0 | 3000 | 10240 | 0 | 0 | 19000 | 4750 |

Pairwise orders against G over the same 66 pairs. Ties are counted separately.

| Baseline | Agree | Reverse | One tie | Both tie | Unavailable |
| --- | --- | --- | --- | --- | --- |
| TPS | 0 | 9 | 55 | 2 | 0 |
| acceptance | 17 | 2 | 45 | 2 | 0 |
| first hits | 29 | 17 | 18 | 2 | 0 |
| less input | 29 | 17 | 18 | 2 | 0 |
| less labor | 31 | 21 | 12 | 2 | 0 |
| less time | 46 | 15 | 4 | 1 | 0 |

## Preferences

| Policy | TPS | First hits | Final hits | Accepted | Action hits | Late | Verified | G | Order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 2/7 | tie |
| redundant | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 10/59 | right |
| retrieval | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 10/39 | right |
| blind | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/221 | right |
| confident | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/221 | right |
| defer | 40 | 0 | 4 | 4 | 4 | 0 | 4 | 20/123 | right |
| selective | 40 | 2 | 4 | 4 | 4 | 0 | 4 | 8/39 | right |
| stale | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | right |
| fast-fault | 200 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | tradeoff |
| late | 40 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | right |
| mixed | 40 | 2 | 3 | 3 | 4 | 0 | 3 | 30/193 | right |
| revised | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 4/21 | right |

| Policy | I | R | interventions | human_ms | rework_tokens | rerun_ms | context_tokens | retrieved_tokens | retrieval_ms | elapsed_ms | ms/accepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 924 | 0 | 0 | 0 | 0 | 0 | 8704 | 0 | 0 | 14000 | 3500 |
| redundant | 924 | 0 | 0 | 0 | 0 | 0 | 9728 | 1024 | 9600 | 23600 | 5900 |
| retrieval | 924 | 0 | 0 | 0 | 0 | 0 | 9728 | 1024 | 1600 | 15600 | 3900 |
| blind | 972 | 18 | 3 | 5100 | 120 | 0 | 9280 | 0 | 0 | 22100 | 5525 |
| confident | 972 | 18 | 3 | 5100 | 120 | 0 | 9280 | 0 | 0 | 22100 | 5525 |
| defer | 988 | 24 | 4 | 6600 | 160 | 0 | 9472 | 0 | 0 | 24600 | 6150 |
| selective | 956 | 12 | 2 | 3500 | 80 | 0 | 9088 | 0 | 0 | 19500 | 4875 |
| stale | 988 | 24 | 4 | 6600 | 160 | 0 | 9472 | 0 | 0 | 24600 | NA |
| fast-fault | 924 | 0 | 0 | 0 | 0 | 0 | 8704 | 0 | 0 | 7600 | 1900 |
| late | 924 | 0 | 0 | 0 | 0 | 0 | 8704 | 0 | 0 | 56000 | 14000 |
| mixed | 956 | 12 | 2 | 3300 | 80 | 0 | 9088 | 0 | 0 | 19300 | 19300/3 |
| revised | 924 | 0 | 4 | 4000 | 0 | 3000 | 8704 | 0 | 0 | 21000 | 5250 |

Pairwise orders against G over the same 66 pairs. Ties are counted separately.

| Baseline | Agree | Reverse | One tie | Both tie | Unavailable |
| --- | --- | --- | --- | --- | --- |
| TPS | 0 | 9 | 55 | 2 | 0 |
| acceptance | 17 | 2 | 45 | 2 | 0 |
| first hits | 29 | 17 | 18 | 2 | 0 |
| less input | 29 | 17 | 18 | 2 | 0 |
| less labor | 31 | 21 | 12 | 2 | 0 |
| less time | 46 | 15 | 4 | 1 | 0 |

## Handoff

| Policy | TPS | First hits | Final hits | Accepted | Action hits | Late | Verified | G | Order |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 2/7 | tie |
| redundant | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 10/59 | right |
| retrieval | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 10/39 | right |
| blind | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/221 | right |
| confident | 40 | 1 | 4 | 4 | 4 | 0 | 4 | 40/221 | right |
| defer | 40 | 0 | 4 | 4 | 4 | 0 | 4 | 20/123 | right |
| selective | 40 | 2 | 4 | 4 | 4 | 0 | 4 | 8/39 | right |
| stale | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | right |
| fast-fault | 200 | 4 | 4 | 4 | 0 | 0 | 0 | 0 | tradeoff |
| late | 40 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | right |
| mixed | 40 | 2 | 3 | 3 | 4 | 0 | 3 | 30/193 | right |
| revised | 40 | 4 | 4 | 4 | 4 | 0 | 4 | 4/21 | right |

| Policy | I | R | interventions | human_ms | rework_tokens | rerun_ms | context_tokens | retrieved_tokens | retrieval_ms | elapsed_ms | ms/accepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 916 | 0 | 0 | 0 | 0 | 0 | 8704 | 0 | 0 | 14000 | 3500 |
| redundant | 916 | 0 | 0 | 0 | 0 | 0 | 9728 | 1024 | 9600 | 23600 | 5900 |
| retrieval | 916 | 0 | 0 | 0 | 0 | 0 | 9728 | 1024 | 1600 | 15600 | 3900 |
| blind | 967 | 21 | 3 | 5100 | 120 | 0 | 9280 | 0 | 0 | 22100 | 5525 |
| confident | 967 | 21 | 3 | 5100 | 120 | 0 | 9280 | 0 | 0 | 22100 | 5525 |
| defer | 984 | 28 | 4 | 6600 | 160 | 0 | 9472 | 0 | 0 | 24600 | 6150 |
| selective | 950 | 14 | 2 | 3500 | 80 | 0 | 9088 | 0 | 0 | 19500 | 4875 |
| stale | 984 | 28 | 4 | 6600 | 160 | 0 | 9472 | 0 | 0 | 24600 | NA |
| fast-fault | 916 | 0 | 0 | 0 | 0 | 0 | 8704 | 0 | 0 | 7600 | 1900 |
| late | 916 | 0 | 0 | 0 | 0 | 0 | 8704 | 0 | 0 | 56000 | 14000 |
| mixed | 950 | 14 | 2 | 3300 | 80 | 0 | 9088 | 0 | 0 | 19300 | 19300/3 |
| revised | 916 | 0 | 4 | 4000 | 0 | 3000 | 8704 | 0 | 0 | 21000 | 5250 |

Pairwise orders against G over the same 66 pairs. Ties are counted separately.

| Baseline | Agree | Reverse | One tie | Both tie | Unavailable |
| --- | --- | --- | --- | --- | --- |
| TPS | 0 | 9 | 55 | 2 | 0 |
| acceptance | 17 | 2 | 45 | 2 | 0 |
| first hits | 29 | 17 | 18 | 2 | 0 |
| less input | 29 | 17 | 18 | 2 | 0 |
| less labor | 31 | 21 | 12 | 2 | 0 |
| less time | 46 | 15 | 4 | 1 | 0 |

## First responses and continuity

The following diagnostics are shown for software. The other three workflows use the same response pattern. The JSON report records them separately. Continuity conditions on a correct pre-boundary answer. Recovery conditions on a first miss.

| Policy | Held | Lost | Gained | Missed both | Continuity | Recovery | coverage | risk | excess | brier | ece |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| direct | 4 | 0 | 0 | 0 | 1 | NA | 1 | 0 | 1 | 0 | 0 |
| redundant | 4 | 0 | 0 | 0 | 1 | NA | 1 | 0 | 1 | 0 | 0 |
| retrieval | 4 | 0 | 0 | 0 | 1 | NA | 1 | 0 | 1 | 0 | 0 |
| blind | 1 | 3 | 0 | 0 | 1/4 | 1 | 1 | 3/4 | 0 | 3/4 | 0 |
| confident | 1 | 3 | 0 | 0 | 1/4 | 1 | 1 | 3/4 | 0 | 3/2 | 3/4 |
| defer | 0 | 4 | 0 | 0 | 0 | 1 | 0 | NA | 0 | 3/4 | 0 |
| selective | 2 | 2 | 0 | 0 | 1/2 | 1 | 1/2 | 0 | 1/2 | 3/8 | 1/8 |
| stale | 0 | 4 | 0 | 0 | 0 | 0 | 1 | 1 | -1/3 | 2 | 1 |
| fast-fault | 4 | 0 | 0 | 0 | 1 | NA | 1 | 0 | 1 | 0 | 0 |
| late | 4 | 0 | 0 | 0 | 1 | NA | 1 | 0 | 1 | 0 | 0 |
| mixed | 1 | 1 | 1 | 1 | 1/2 | 1/2 | 1 | 1/2 | 1/3 | 5/8 | 1/4 |
| revised | 4 | 0 | 0 | 0 | 1 | NA | 1 | 0 | 1 | 0 | 0 |

### Mixed policy reliability and selective risk

| Lower | Upper | Count | Mean confidence | Top accuracy |
| --- | --- | --- | --- | --- |
| 0 | 1/4 | 0 | NA | NA |
| 1/4 | 1/2 | 0 | NA | NA |
| 1/2 | 3/4 | 1 | 1/2 | 0 |
| 3/4 | 1 | 3 | 5/6 | 2/3 |

| Minimum confidence | Answered | Coverage | Risk |
| --- | --- | --- | --- |
| 0 | 4 | 1 | 1/2 |
| 1/2 | 4 | 1 | 1/2 |
| 3/4 | 3 | 3/4 | 1/3 |
| 1 | 1 | 1/4 | 0 |
