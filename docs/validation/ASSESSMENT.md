# Does eTPS measure completed useful work?

**No universal interpretation survives.** On a single fixed script, missing
one more obligation raised the accepted index while increasing user bytes,
re-supply bytes and time. Keep the components visible. Treat RR as a
description of scripted input, and withhold productivity rankings from eTPS.
No alternative is adopted here.

This is Codex-authored synthetic development research at baseline
`c2e43bca780a160677d65d37e79f25ab977b3920`. The eTPS author Joshua Holliday
also develops Nyx and owns the control arms. This conflict limits claims of
independence. The design has no Nyx-specific credit, uses no system outputs
and allows any arm to lose. Separate analytical reviews within this work
do not constitute independent external validation.

[Protocol and falsifiers](OBJECTIVES.md) · [Exact paired evidence](RESULTS.md) ·
[Candidate contracts and decisions](DECISIONS.md) · [Development ledger](../DEVELOPMENT_LEDGER.md)

## Start with the outcome

Let N count generated tokens in matched backend intervals of duration D,
and T measure end-to-end elapsed seconds. Let U count tasks whose mandatory
final assertions and actions are correct, accepted and within budget.
A failed first answer may be repaired. One completed task earns at most one
unit. With positive N, D and T, the following is an identity.

```text
generation throughput v = N / D
useful completion rate G = U / T = v × (D / T) × (U / N)
experimental index E = v × (1 − R / I)
```

The factors after v in G are the share of serial time in measured generation
and the yield of completed tasks per generated token. They account for
waiting and for work spent on failed trials. With overlapping requests,
use one observation window and avoid interpreting summed durations as a
fraction of that window. G can still exist when generation telemetry is absent.

For an accepted trial with one useful completion, equality E = cG requires
**c = N(T/D)(1 − R/I)** token equivalents per task. There is no reason for c
to stay constant when verbosity, prefill, retries, retrieval, user interaction
or persistence change. Matching units alone cannot establish a conversion.
Ordering is a weaker claim than equality. For two accepted trials, E prefers
the first when v₁/v₂ exceeds (1−RR₂)/(1−RR₁), assuming positive denominators.
Time prefers it when T₁ < T₂. The two conditions can vary independently.

Let h be the fraction passing first probe, s the conditional probability
of passing finally given a first miss, and p the probability of still passing
given a first success. For one assertion the final pass probability is
hp + (1−h)s. With preserved successes it reduces to h + (1−h)s.
For many assertions acceptance requires their **joint** success plus action
and budget constraints. Neither mean first retention nor mean final accuracy
determines that intersection. For example, over two tasks of two assertions
each, two half-correct tasks and one perfect plus one wholly wrong task
both yield 50% accuracy but have zero versus one acceptable task.
In v0.2 first observations are per active tested obligation, so unprobed
obligations require coverage reporting. A recap can also precede a first probe.

v0.1 multiplies raw TPS by weighted efficiency, quality and continuity.
The [legacy arithmetic](../../scorer.py) gives 50 for a 100 TPS failed
single-turn task with only the failure penalty, versus 40 for a clean 40 TPS
success. The [test](../../tests/test_foundational_validation.py) preserves
this historical counterexample. v0.2 correctly withholds E on a rejected
trial. Conditioning on acceptance still leaves the cost of failures invisible
in survivor averages.

## What the byte ratio knows

Write S for scheduled bytes, R for the union of eligible re-supply bytes,
and F for all other bytes on extra recovery messages. Then

```text
I = S + R + F
RR = R / I                       E = v(S + F) / I
ΔRR after adding (r, f) = [r(S + F) − Rf] / [I(I + r + f)]
```

At fixed positive S and v with F fixed, E falls with R and rises with v.
Increasing S or F at fixed R > 0 dilutes RR. When F = 0 and S and v are
constant, E orders successful one-task trials exactly by inverse I. This
special case explains why seemingly supportive tests can pass. Introducing
a correction with uncounted framing f can reverse that monotonicity.

For n tested obligations, one equal-sized correction r > 0 per first miss,
no framing, full exposure and no further retries, m = n(1−h) gives

```text
RR = rm / (S + rm)               m = S RR / [r(1 − RR)]
```

The two statistics are invertible at fixed positive S, n and r. More
generally, let Y contain the full ordered branch outcomes, including field
routes and stops, and Z fix the script, variant schedule, obligations,
exposure and accounting. Under deterministic delivery, RR = g(Y,Z) on
available trials. Thus H(RR | Y,Z) = 0 and I(RR ; U | Y,Z) = 0 by the
conditional mutual information identity. Here I(· ; ·) means information,
not input length. Adding RR to a predictor with the full path can supply a
useful engineered feature for a restricted model but supplies no new
observation. A randomized variant, unseen field mask, or actual human effort
outside Z changes the conditioning problem.

A count loses identity. Missing only A or only B gives the same 1/2
retention and different RR (1/3 and 1/31). The tests exhaust nine first
outcome paths, two stipulated rates and two delays. Within each path there
is exactly one RR and two wall times. An immediate-fail policy can even
produce RR = 0 for both complete success and failure. A scripted byte ratio
cannot recover the effort a person would expend unassisted.

## Executed attacks

The [sweep](../../experiments/validation.py) calls the actual pure scorer.
Synthetic token and clock values exercise arithmetic. Offline verification
in the runner still withholds TPS. A and B label missed obligations, +6
adds six seconds and verbose+6 specifies a higher token count in identical
generation intervals. The experiment stipulates those counts, without
inferring a tokenizer or asserting a model can realize them.

| Point | First retention | R / I | TPS | E | Seconds | Useful tasks/s |
|---|---:|---:|---:|---:|---:|---:|
| A+0 | 1/2 | 10 / 30 | 41 | 82/3 | 3 | 1/3 |
| AB+0 | 0 | 11 / 41 | 41 | 30 | 4 | 1/4 |
| clean+0 | 1 | 0 / 20 | 41 | 41 | 2 | 1/2 |
| clean+6 | 1 | 0 / 20 | 41 | 41 | 8 | 1/8 |
| verbose+6 | 1 | 0 / 20 | 60 | 60 | 8 | 1/8 |

The extra B correction in AB+0 is `Reminder: x`. Only x is the state span.
The ten framing bytes outweigh the one added state byte in the ratio.
At two framing bytes the order ties. Beyond two, the extra miss is rewarded.
Changing no first outcomes and adding six seconds leaves E unchanged.
Increasing tokens in that same total time can then raise E without creating
another useful completion.

The table counts strict agreement / strict reversal / one-sided tie / joint
tie over all 36 [identified pairs](RESULTS.md#paired-orders).
Each comparison uses the same objective and the same pairs. Zero reversals
alone can conceal a measure that never distinguishes two points.

| Ordering statistic | Lower bytes per acceptance | Lower seconds per acceptance |
|---|---:|---:|
| Higher experimental eTPS | 22 / 8 / 2 / 4 | 17 / 12 / 7 / 0 |
| Higher generation TPS | 6 / 0 / 26 / 4 | 3 / 4 / 27 / 2 |
| Lower RR | 22 / 8 / 0 / 6 | 17 / 11 / 7 / 1 |
| Lower R | 26 / 4 / 0 / 6 | 19 / 9 / 7 / 1 |
| Higher retention | 26 / 0 / 4 / 6 | 18 / 8 / 7 / 3 |
| Higher final accuracy | 0 / 0 / 30 / 6 | 0 / 0 / 33 / 3 |
| Higher useful tasks/s | 19 / 9 / 7 / 1 | 33 / 0 / 0 / 3 |

Four E reversals affect both objectives. The grid was designed to find
failures. Pairs share points and have no population interpretation.
Useful rate agrees with elapsed cost here by construction because every
trial earns one unit. It reverses nine byte comparisons. No scalar wins
both objectives by definition.

### Representation and policy sensitivity

- In [separate scripts](RESULTS.md#representation-checks), the same stipulated
  correction changes from 10 to 29 bytes with wording. Unicode composition
  alone changes 19 to 20 bytes. Padding scheduled input lowers RR to 1/5.
  These are expected changes in UTF-8 accounting. Semantic invariance fails
  even with fixed time and final success. Human reading cost was never observed.
- Spacing alone flips a within-script order. In each script the clean trial
  scores 20 and finishes in two seconds. With 33 TPS and one miss, the
  recovered trial takes three seconds. Its E is 660/32 with `A=abcdefghij`
  and 660/34 with `A = abcdefghij`. The spelling changes for both arms
  before each comparison. No results are pooled across designs.
- Under the shared [retry policy](RESULTS.md#policy-expectations), a blind
  uniform guess on B hits with probability 1/k while abstention never hits.
  Both policies always finish correctly. With k = 4, mean RR is 3/124 versus
  1/31 and mean time is 11/4 versus 3 seconds. A lucky answer saves a retry.
  This is real under the stipulated cost model, yet gives no evidence of
  knowledge. A wrong action with irreversible cost could change the preference.
- Incorrect finals and accepted recoveries can have identical RR. One of
  each in the B fixture consumes 62 bytes and six seconds per acceptance.
  A deliberately misdeclared success terminal also passes structural checks
  after a wrong retry. An external check rejects useful credit there and
  beyond 12 seconds. This exposes the limits of trusting task declarations.

## Methodological basis

1. [Cronbach & Meehl (1955)](https://doi.org/10.1037/h0040957) motivate
   testing predictions of the intended construct. Exact replay verifies
   accounting. Invariance, discrimination and external orders challenge
   its interpretation. A claim about human labor requires human evidence.
2. [Shannon (1948)](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x)
   distinguishes message coding from meaning. A realized UTF-8 length
   is neither entropy nor a count of propositions. Even a perfectly
   repeatable code can weight equivalent representations differently.
3. [Gneiting & Raftery (2007)](https://doi.org/10.1198/016214506000001437)
   motivate a proper score for probability reports. For true distribution
   p and forecast q, expected multiclass Brier loss is
   1 − ‖p‖² + ‖q−p‖². It is minimized at q = p. A single realized loss
   cannot establish calibration. [Geifman & El-Yaniv (2017)](https://arxiv.org/abs/1705.08500)
   motivate reporting error conditional on answering together with coverage.
4. [RFC 5166](https://www.rfc-editor.org/rfc/rfc5166) describes goodput
   in terms of useful delivered traffic. Here a task needs a separately
   verified completion unit. An input fraction cannot identify duplicate
   or useful output tokens. [MLPerf Inference](https://arxiv.org/abs/1911.02549)
   motivates declaring scenario, quality, load and latency constraints
   before interpreting throughput. Neither reference validates this index.
