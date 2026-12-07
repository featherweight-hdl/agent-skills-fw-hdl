# Smells: explicit timing that probably should not be there

Each is a candidate to lift. For each hit, find the spec or contract item that requires the
cycle; if there is none, record it as an opportunity (what it pins, what relaxing buys, what it
costs).

| # | Smell | Usually means | Lift to | Typical payoff |
|---|---|---|---|---|
| S1 | `step()`/`always_ff` drives `valid`/`ready`/`ack` by hand for an *internal* interface | hand-written control pins the latency | boundary relation (API or `fw_rv_if`); realization chosen at lowering | Fmax: stages and buffering become free |
| S2 | one-cycle pulse signals between blocks (`done`, `evt`, `start`, `load`) | an event whose timing is free | queued notification with a causal ordering | decouples blocks; removes cross-block paths |
| S3 | a struct of every register field exported as wires to all consumers | state with undeclared access patterns | store with per-field patterns | area, clock power; enables arrays |
| S4 | N-way mux copying one instance's state into a consumer ("snapshot") | indexed access written as parallel access | sampled, indexed read | removes a wide mux; enables latch array/SRAM |
| S5 | combinational path from one block's internal state to another block's output pin | a select decoded from internal state | an ownership or status flag with a declared relation | takes internal logic off pin paths |
| S6 | "registered next cycle" / "N cycles after" in a theory of operations, carried into the design | reference behavior, not requirement | check the contract; usually latency free | — |
| S7 | selection or arbitration evaluated in one cycle, used once per long operation | latency free, hidden in a cycle | an API that may take cycles or run ahead (re-validate at use) | Fmax at large N; hides turnaround |
| S8 | progress counters written back to visible registers every cycle | visibility over-specified | write-back at the coarsest point the contract allows (bounded staleness) | area, power; enables S3/S4 |
| S9 | separate hand-written serial and overlapped/pipelined variants | an elastic edge chosen by hand | one source with an elastic edge | one thing to verify |
| S10 | an ordering that holds only because of which cycle things happen | implicit ordering | an explicit ordering relation | correctness under every schedule |
| S11 | a wide one-cycle reduction or decode (interrupt OR over all sources, address decode + read mux) | a pure function with a fixed stage count | a function; stage placement at lowering | Fmax |
| S12 | reset on every datapath/config register | reset as a habit | reset only what the contract compares before a write | area; reset fanout |
| S13 | a process (`run()`) that waits on clock edges (`tick`) to sequence work | R2 timing in what could be R3 | port calls without edges; timing from the callee | schedule freedom |
| S14 | per-word loop with add/compare on the loop-carried path written inline | recurrence the lowering cannot see | named functions; compute one iteration ahead | Fmax inside processes |

## Where to look

- **Documents**: theory of operations ("registered", "pulses for one cycle", "N cycles after"),
  hardware architecture ("cycle-level", "one cycle", "combinational", "snapshot"), any block
  marked L1 / R1 without a reason tied to the contract.
- **fw-hdl source**: `step()` writing handshake signals; signals named `*_pulse`, `*_evt`,
  `*_start`, `*_done`; `tick()` in `run()`; arrays of structs read through a select index.
- **RTL**: FSMs that sequence other blocks; `always_ff` that copy a selected entry; outputs
  driven through muxes selected by another block's state.
- **Timing reports**: the worst paths almost always cross one of S1, S4, S5, S11. Map each
  reported path to a smell before proposing a fix.

## Not smells (cycles that are real)

- Pin protocols: Wishbone/AXI handshakes at the pins, a one-cycle pulse *width* on an output,
  level outputs. These live in kits and pin adapters.
- A requirement that names a cycle (a specified latency, a cycle-accurate interface to an
  external block that cannot change).
- The reference-timing schedule (`ref`) itself: it is a lowering choice, kept on purpose as a
  timing oracle, not a property of the source.
