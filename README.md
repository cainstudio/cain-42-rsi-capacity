# CAP-1 — capacity is the binding constraint

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**75,000 task-runs, two seeds.** The RTR line said retention was the bottleneck. This study asks the next question: **does a larger memory remove the need for curation?**

## Design

- 10 primitives over Z/32 give **75 distinct two-step behaviours**.
- A **universe of 56** is used by **three-chunk tasks**; the inherited base holds **8**.
- Four generations propose **12 true new chunks + 12 distractors** each.
- A task is solved iff all three chunks are in the library (exact membership; capacity is isolated by design).
- Admission probe: 128 three-chunk tasks; add a proposal only if it raises covered chunk-slots by ≥2.
- Capacity swept **8 / 16 / 32 / 64 / 128**; arms FROZEN, GROW (blind), ADMIT, LRU, LFU.
- 2 seeds × 300 tasks × 5 generations × 5 capacities × 5 arms = **75,000 rows**.

## Result (generation 4, pooled)

| Capacity | FROZEN | GROW | ADMIT | LRU | LFU |
|---:|---:|---:|---:|---:|---:|
| 8 | 0.003 | 0.003 | 0.002 | 0.007 | 0.003 |
| 16 | 0.000 | 0.017 | 0.022 | 0.013 | 0.025 |
| 32 | 0.002 | 0.047 | **0.172** | 0.138 | 0.158 |
| 64 | 0.005 | 0.633 | **1.000** | 1.000 | 1.000 |
| 128 | 0.005 | **1.000** | **1.000** | 1.000 | 1.000 |

Items at generation 4, capacity 128: ADMIT **56.0** true items; GROW **72.5** items (56 true + distractors). Verified admission reaches the same ceiling with **16.5 fewer slots**.

**The threshold:** blind growth needs **75 slots** (every proposal) to reach 1.000; verified admission needs **56** (every true behaviour). Below 56, no policy reaches the ceiling. At 64, blind growth is 0.633 while admission is 1.000.

## Verdict

**`CAPACITY_IS_THE_BINDING_CONSTRAINT`** — all six hypotheses pass on both seeds.

- H1 capacity is monotone: GROW 1.000 at 128 vs 0.003 at 8.
- H2 blind growth reaches the ceiling at 128.
- H3 at 64, verified admission beats blind growth by **+0.367**.
- H4 verified admission reaches 1.000 at 64 with 56 true items.
- H5 FROZEN is stale (0.005).
- H6 admission compresses: 56 vs 72.5 items at the same capability.

**The honest reading:** in this substrate, **capacity buys capability**, and curation is a **compression substitute** when capacity is scarce. It is not evidence of general intelligence; the substrate is constructed and membership is exact.

## The trinity

- **FALSEWORK:** `FALSEWORK.json` — grade REAL (low-severity seeded-RNG notes only).
- **KEYSTONE witness:** `witness.py` — real system GROW128 1.000, ADMIT64 1.000; a no-growth broken system scores 0.000. `WITNESS.txt`.
- **PROOFLOOP:** `LOOP.json` — DETECT → PROVE → SIGN → EXPORT; `verify_offline.py` recomputes every rate and re-runs the witness.

## Limits

- Constructed substrate; capacity is counted in **library items**, not bytes, latency or money.
- Exact membership is deliberate: this isolates capacity from search and reasoning.
- One substrate family; no external benchmark, no customer workload.
- Study-signed, **not OMEGA-sealed**; external verification of this repository: open.

## Related

- RTR-1/2/3: retention and partitioning do not recover unbounded growth (GROW ≈0.58 vs 64-item retention ≈0.19).
- This study: the capacity curve reaches 1.000 at 128 and the curation requirement disappears above 75 slots.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

## External verification of CAIN-42
[Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) signed a paid offline review of 100 public repositories (165 checks, 8 December 2026). [Darla Brown](https://zenodo.org/records/25246277) signed a reproduction of the frozen KSR-81R engine (15 December 2026; raw output not public yet). Neither covered this repository.
