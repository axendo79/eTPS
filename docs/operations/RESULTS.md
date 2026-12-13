# Operational measurements

Synthetic task schedules and mocked providers. Times in ms unless marked. NA means unavailable or inapplicable. JSON retains per-field sources and reasons. Each window stands alone. No cross-clock total or system ranking.

## Project

| Planned | Submitted | Valid | Window | Occupied | Verified | Tasks/s |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 5 | 5 | 10000 | 10000 | 4 | 2/5 |

| Task | Agent | Sessions | Terminal | Correct | Review | On time | Units | Mode | Latency | Output tokens/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| patch | builder | 1 | completed | yes | yes | yes | 1 | autonomous | 4800 | 45 |
| sources | analyst | 1 | completed | yes | NA | yes | 1 | assisted | 4700 | 40 |
| resume | planner | 2 | completed | yes | NA | yes | 1 | NA | 2500 | 50 |
| cad | designer | 1 | completed | yes | NA | yes | 1 | autonomous | 3500 | 40 |
| interrupted | builder | 1 | failed | NA | NA | yes | 0 | NA | 2000 | 40 |

| Task | Approval wait | Logged human | Help conflict | Corrections | Retries | Rework | Review | Prompt tokens | Compactions | Retrieval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| patch | 0 | 0 | no | 0 | 1 | 600 | 1200 | 1760 | 0 | 0 |
| sources | 800 | 400 | no | 1 | 0 | 0 | NA | 1100 | 0 | 800 |
| resume | 0 | 0 | NA | 0 | 0 | 0 | NA | 768 | 1 | 0 |
| cad | 0 | 0 | no | 0 | 0 | 0 | NA | 500 | 0 | 0 |
| interrupted | 0 | 0 | no | 0 | 0 | 0 | NA | 900 | 0 | 0 |

| Scope | CPU ns | GPU busy ns | Peak RSS bytes | Energy µJ |
| --- | --- | --- | --- | --- |
| NA | NA | NA | NA | NA |

## Dispatch

| Planned | Submitted | Valid | Window | Occupied | Verified | Tasks/s |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2 | 2 | 4000 | 2500 | 2 | 1/2 |

| Task | Agent | Sessions | Terminal | Correct | Review | On time | Units | Mode | Latency | Output tokens/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| local | local-client | 1 | completed | yes | NA | yes | 1 | autonomous | 1800 | NA |
| remote | remote-client | 1 | completed | yes | NA | yes | 1 | autonomous | 2500 | NA |

| Task | Approval wait | Logged human | Help conflict | Corrections | Retries | Rework | Review | Prompt tokens | Compactions | Retrieval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| local | 0 | 0 | no | 0 | 0 | 0 | NA | NA | 0 | 0 |
| remote | 0 | 0 | no | 0 | 0 | 0 | NA | NA | 0 | 0 |

| Scope | CPU ns | GPU busy ns | Peak RSS bytes | Energy µJ |
| --- | --- | --- | --- | --- |
| NA | NA | NA | NA | NA |

## Challenge

| Planned | Submitted | Valid | Window | Occupied | Verified | Tasks/s |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 5 | 5 | 3000 | 1500 | 4 | 4/3 |

| Task | Agent | Sessions | Terminal | Correct | Review | On time | Units | Mode | Latency | Output tokens/s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fast-wrong | worker-0 | 1 | completed | no | NA | yes | 0 | NA | 200 | 400 |
| blind | worker-1 | 1 | completed | yes | NA | yes | 1 | autonomous | 1500 | 40 |
| certain | worker-2 | 1 | completed | yes | NA | yes | 1 | autonomous | 1500 | 40 |
| hidden-help | worker-3 | 1 | completed | yes | NA | yes | 1 | assisted | 1500 | 40 |
| missing-usage | worker-4 | 1 | completed | yes | NA | yes | 1 | autonomous | 1500 | NA |

| Task | Approval wait | Logged human | Help conflict | Corrections | Retries | Rework | Review | Prompt tokens | Compactions | Retrieval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fast-wrong | 0 | 0 | no | 0 | 0 | 0 | NA | 500 | 0 | 0 |
| blind | 0 | 0 | no | 0 | 0 | 0 | NA | 500 | 0 | 0 |
| certain | 0 | 0 | no | 0 | 0 | 0 | NA | 500 | 0 | 0 |
| hidden-help | 0 | 0 | yes | 0 | 0 | 0 | NA | 500 | 0 | 0 |
| missing-usage | 0 | 0 | no | 0 | 0 | 0 | NA | NA | 0 | 0 |

| Scope | CPU ns | GPU busy ns | Peak RSS bytes | Energy µJ |
| --- | --- | --- | --- | --- |
| NA | NA | NA | NA | NA |

| Task | Opportunities | Coverage | Risk | Excess hits | Brier | ECE |
| --- | --- | --- | --- | --- | --- | --- |
| fast-wrong | 4 | 1 | 0 | 1 | 0 | 0 |
| blind | 4 | 1 | 3/4 | 0 | 3/4 | 0 |
| certain | 4 | 1 | 3/4 | 0 | 3/2 | 3/4 |
| hidden-help | 4 | 1 | 0 | 1 | 0 | 0 |
| missing-usage | 4 | 1 | 0 | 1 | 0 | 0 |

## Provider clocks

| Route | Clock | Input tokens | Output tokens | Provider decode tokens/s |
| --- | --- | --- | --- | --- |
| local | local-provider | 100 | 40 | 80/3 |
| remote | remote-provider | 100 | 40 | 50 |

## Memory configurations

Each configuration has its own 6,000 ms window and one 4,000 ms deadline. Prompt tokens include returned context. Write and retrieval times are stipulated.

| Configuration | First hit | Corrections | Final hit | Records returned | Store writes | Write ms | Lookup ms | Prompt tokens | Elapsed | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full-context | yes | 0 | yes | 8 | 0 | 0 | 0 | 64 | 1100 | 1 |
| reset-only | no | 1 | no | 0 | 0 | 0 | 0 | 40 | 1700 | 0 |
| chronological | no | 1 | yes | 4 | 5 | 250 | 200 | 52 | 2150 | 1 |
| exact | yes | 0 | yes | 4 | 4 | 200 | 200 | 52 | 1500 | 1 |
| full-text | yes | 0 | yes | 6 | 4 | 200 | 200 | 58 | 1500 | 1 |
| external | yes | 0 | yes | 4 | 4 | 200 | 200 | 52 | 1500 | 1 |
| external-excess | yes | 0 | yes | 4 | 4 | 200 | 3800 | 52 | 5100 | 0 |

Provider clocks exclude client waiting. Occupancy is a union. Goodput includes idle and failed time within a declared window. Logged human time omits unobserved assistance. No real model usage, mechanical strength, user effort or energy savings are established.
