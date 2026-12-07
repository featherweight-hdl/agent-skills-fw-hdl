# Verification of intent-captured designs

## The bench is schedule-independent, or it pins the design

A bench that checks by relation carries over unchanged across schedules:

- pin-level protocol checks (kit monitors);
- per-operation comparison for E1 interfaces (same operations, data, side effects, in order);
- final-image comparison for bulk data (memory image at completion points);
- ordering rules checked on traces (each rule from the ordering table is one check).

A bench that compares internal signals cycle by cycle, or asserts "X one cycle after Y" inside
the chip, has to be rewritten for every schedule. Do not write one. Internal assertions are
fine when they state a relation ("no event before the drain token") rather than a cycle.

## What to run

- The full suite on the **reference-timing schedule** (cycle counts compared against the
  reference where it is the timing oracle) and on at least one **relaxed schedule**.
- **Stall injection on every elastic edge**, not only on external interfaces: it is what makes
  behavior that depends on internal latency visible.
- **Random delays** at the memory/bus targets.

## Checks that relaxing adds

| Relaxation | Add |
|---|---|
| run-ahead decisions (arbitration, prefetch) | a stale decision is never used: re-validation at use is exercised (state changes between decision and use) |
| more in flight (buffers, queues) | cancellation under random delays and stalls: nothing issued after the abort is visible, result is the allowed prefix |
| shared stores (array instead of flops) | arbitration between ports never loses or reorders a write; read-after-write visibility rule holds |
| queued events | per-instance event order; events causal after their data |
| coarser write-back | readback during an operation stays within bounded staleness (monotonic) |

## Mutants

Hand-made mutants (one per bug class) check the checkers. Mutants written against internal
signals of one implementation ("done one cycle early") must be re-expressed at the pins or the
scoreboard, or rebound, when the implementation changes; prefer pin/scoreboard-level mutants
from the start.

## Per-schedule correctness

The lowering's own checks (collapsed-function equivalence for regions, controller templates,
process checks; fw-hdl-sync process-synthesis §5.6, §12) establish that each schedule implements
the source. The bench establishes that the source meets the requirements. Verification effort
then scales with the source, not with the number of schedules.
