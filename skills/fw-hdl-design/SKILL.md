---
name: fw-hdl-design
description: Design hardware in Featherweight-HDL (fw-hdl) so that timing is chosen at lowering, not written by hand — capture each block's intent (boundary relation, ordering relations, state with declared access patterns, pure functions, cancellation) instead of hand-cyclized control, leaving cycles only at the pins. Use when designing a new fw-hdl block or IP, writing or reviewing a hardware architecture document, breaking an existing design (fw-hdl classes, SV modules, or reference RTL) down into latency-insensitive intent, looking for explicit timing that the spec or equivalence contract does not require, or finding where latency can be traded for Fmax or area. Not for fw-hdl syntax and APIs (see the fw-hdl skill) or the IP onboarding process (see fw-ip-onboard).
---

# fw-hdl design: capture intent, let lowering choose the cycles

Timing closure is a long pole. When a block's cycles are written by hand, every timing change
is a re-implementation, and verification re-verifies the designer's pipelining along with the
function. When the source states what the design must do and which orderings are observable,
the lowering spreads the computation across cycles, and a timing change is a different schedule
of the same checked source.

This is **not HLS**. The source keeps the architecture: blocks, state, ports, which work is
sequential, what is shared. It stops stating *cycles* where nothing requires them.

## The rule

**Cycles are real only at pins.** A pin protocol (Wishbone classic, a one-cycle pulse, a level
output) has cycle shape; that shape lives in a protocol kit or a thin pin adapter. Everything
inside the pins is described without cycles unless a requirement names one.

The requirement comes from the spec, or for an onboarded IP from its equivalence contract. If a
relation there is "latency free" or "final image", the source must not pin a cycle.

## Vocabulary

| Term | Meaning |
|---|---|
| E0 / E1 / E2 / E3 | relation on a connection (fw-hdl-sync process-synthesis §3.2): E0 cycle-exact; E1 same operations and data in order, latency free; E2 per-connection order plus declared causal constraints; E3 reordering the protocol allows |
| final image | only the final state (eg memory contents) is compared; fw-ip-onboard contracts call this E4 |
| R0-R3 | rungs: R0 opaque RTL; R1 sync (`step()`/`comb()`), may contain dataflow regions; R2 timed process (edges written); R3 untimed process network (`run()` with port calls). Lowering goes R3 → R1 → SV |
| region | sync code that is datapath only; the engine owns its controller and stage count |
| elastic edge | a connection that can take extra stages or a FIFO without changing any compared result |
| schedule | one lowering choice of cycles for a source; the reference's timing is one schedule (`ref`), not the source |

## The five statements

Describe every block inside the pins by five statements, not by its cycles.
Details, constructs and examples: [reference/five-statements.md](reference/five-statements.md).

1. **Boundary relation.** What crosses, as transactions or tokens, and under which relation (E1,
   final image, ...). Not pins.
2. **Ordering relations.** Each observable ordering rule as *aligned*, *causal*, *hazard*,
   *reorder-then-restore*, or *bounded staleness*. Enforce at the latest observable point.
3. **State with declared access.** Per piece of state: writers, readers, and access pattern
   (*continuous*, *sampled at an event*, *indexed*, *software only*). The pattern decides flops vs
   latch array vs SRAM, and where read stages may go.
4. **Pure functions.** Decode, select, next-address, reduction trees: functions without stage
   boundaries; the lowering places registers.
5. **Cancellation.** What abort means: what is dropped, what drains, what becomes visible, in
   which order. More in flight means more to cancel, so state it as a rule.

Sequential algorithms are processes (R3: `run()` calling APIs on ports, or a module-tier untimed
`always`), with their loop-carried arithmetic stated as functions.

## Workflow

| Task | Do |
|---|---|
| New block or IP | [reference/procedure.md](reference/procedure.md) "New design"; write the intent document from [templates/design-intent.md](templates/design-intent.md) |
| Review or break down an existing design | [reference/procedure.md](reference/procedure.md) "Breakdown"; check every explicit cycle against [reference/smells.md](reference/smells.md) |
| Find PPA opportunities | the breakdown's smell list *is* the opportunity list; rank by measured paths and area ([reference/procedure.md](reference/procedure.md) "Ranking") |
| Plan verification of a relaxed design | [reference/verification.md](reference/verification.md) |
| Decide what can be written today | [reference/lowering-status.md](reference/lowering-status.md) (dated; re-check) |
| See it done | [reference/example-wb-dma.md](reference/example-wb-dma.md) |

## Ground rules

- **Every fixed cycle needs a citation.** For each place the source fixes a cycle, name the
  spec or contract item that requires it. No item: it is a smell, and a candidate to lift.
- **Write the intent even when it does not lower yet.** Put a hand-chosen realization *behind
  the same interface* the intended construct would present, record it as debt, and keep the
  source unchanged when the construct lands. The intent is stated once; lowering improves
  under it.
- **Ordering is explicit.** An ordering that holds only because of which cycle things happen in
  is a latent bug for every other schedule. State it as a relation.
- **Define at least two schedules**: the one that reproduces the reference or spec timing, and
  one relaxed. Run the same contract-level bench on both.
- **The bench checks relations, not cycles.** Pin-level protocol checks, final-image and
  per-access comparisons, ordering checks on traces. A bench that checks internal cycles pins
  the design; do not write one.
- **Pin adapters stay thin.** Cycle shape belongs in protocol kits (`fw-proto-*`) and pin
  adapters; do not let it leak inward.
- **Zuspec IR, not one engine.** Intent is captured in fw-hdl and lowered through Zuspec IR;
  never write a block against a specific synthesis engine's input format.

## Related skills

- `fw-hdl`: the API (components, `step()`/`comb()`/`run()`, ports, std, protocols).
- `fw-proto-kit`, `fw-proto-wb`: where pin-level cycle shape lives.
- `fw-ip-onboard`: the onboarding process; this skill serves its §5 design and §11 PPA phases.
