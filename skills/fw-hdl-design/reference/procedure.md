# Procedure

## Breakdown of an existing design

Input: a design (fw-hdl source, SV modules, reference RTL, or a design document) and its
requirements (spec, or an equivalence contract for an onboarded IP).

1. **Pins.** List every pin group and its real cycle shape (protocol, pulse width, level).
   Everything else is a candidate.
2. **Requirements.** From the spec/contract, list each relation per interface (E0/E1/.../final
   image) and each ordering rule. Mark which are latency free. Most internal ones are.
3. **Explicit cycles.** For each block, mark every place a cycle is fixed: `step()` control,
   pulses, "registered next cycle", snapshots, one-cycle functions, clock waits in processes.
   For each, cite the requirement that needs it. No citation: record it against
   [smells.md](smells.md).
4. **Recast.** Write each block as the five statements
   ([five-statements.md](five-statements.md)).
5. **Ordering table.** Map each ordering rule to a kind, an enforcement element and its cost;
   mark the rules that close a loop (they bound throughput).
6. **Cancellation.** Write the rule for each abort source.
7. **Lowering status.** For each construct the recast needs, check
   [lowering-status.md](lowering-status.md). Where it does not lower, choose a hand realization
   behind the same interface and record the debt.
8. **Schedules.** Define the reference-timing schedule and at least one relaxed schedule.
9. **Verification.** Check the bench is contract-level and list what changes
   ([verification.md](verification.md)).

Output: an intent document from [../templates/design-intent.md](../templates/design-intent.md),
and an opportunity list (step 3's smells with payoff and cost).

## New design

Start from the requirements, not from a block diagram with cycles:

1. Pins and their protocols; pick kits.
2. Interfaces between blocks as boundary relations; default E1 unless a requirement says more.
3. State and its access patterns; group by pattern.
4. Sequential algorithms as processes; computation as functions; ordering rules as relations.
5. Cancellation per abort source.
6. Only then: which pieces need hand realizations today (lowering status), and the schedules.

## Ranking opportunities

Rank by evidence, not by count:

1. **Measured worst paths.** Map each reported path to a smell (usually S1, S4, S5, S11). Those
   items first.
2. **Area and clock power.** Flop-heavy state with a sampled or indexed pattern (S3, S4, S8):
   the largest structural lever, and it grows with instance count.
3. **Throughput loops.** Rules that close a loop (from the ordering table): turnaround hidden by
   run-ahead (S7) or buffering.
4. Enablers (S2, S10, S13, S14): small alone; they make the others possible.

For each item write: what it pins today, the relaxed form, the payoff (with numbers where
measured; mark estimates as guesses), the cost (latency, area, verification), and the construct
it needs.

## When the reference is the oracle

For an onboarded IP, keep the reference-timing schedule as a separate, selectable lowering so
cycle counts can still be compared against the reference. Do not let it shape the source.
