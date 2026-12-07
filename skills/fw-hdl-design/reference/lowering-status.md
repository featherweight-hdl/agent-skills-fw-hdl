# What lowers today

**Dated 2026-12-06. This changes; re-check** fw-hdl-fe-sv tests and fw-hdl-sync
`docs/design/process-synthesis.md` §0 before relying on a row. Update this file when a row
changes.

| Intent | Construct | Lowers (fe-sv → SV) | Until it does |
|---|---|---|---|
| sync logic | `step()` / `comb()` | yes | — |
| elastic edge, ready/valid | `fw_rv_if`, std FIFOs | yes | — |
| task ↔ sync boundary | `fw_to_sync` / `fw_from_sync` crossings | yes (ready/valid ports) | — |
| process with port calls | `run()` calling an API through a bound port | a subset (no `fw_time`; fixed arrays); check the cases you need with a probe | put/get records into a sync transactor |
| queued events | `fw_sync_notify` | partial (port/transactor emit tested) | one-cycle signals behind an event interface |
| store with access patterns (flops / latch array / SRAM) | — | no construct; fixed flop arrays only; class arrays do not lower | flops, grouped by access pattern so storage changes in one place |
| register block from SystemRDL | — | missing | hand-written from the RDL, field for field |
| arbiter element | — | missing | pure function + state in sync code |
| bus target whose `run()` is bound to sync logic | kit target (eg `wb_target`) | no (FW-E-RUN-UNBOUND-API alone) | hand-written target presenting the transaction boundary |
| dataflow region: engine-chosen stages/controller | region (process-synthesis D1-D3) | not started | hand-placed stages behind the function boundary |
| ordering relations in IR + enforcement elements | process-synthesis D4 | not started | hand-written enforcement, one place per relation |
| engine-chosen connection realizations | process-synthesis S1, S3 | not started | elastic edges with a hand-chosen realization |
| module-form source (bundle ports, untimed `always`) | fw-hdl-sync module-intent tiers | no module front end yet; simulates on Verilator/xsim | class form for anything that must lower |

Writing intent ahead of these is still the point: the source states it once; the first lowering
is a fixed, hand-chosen schedule, and it improves as the rows above land, without touching the
source.
