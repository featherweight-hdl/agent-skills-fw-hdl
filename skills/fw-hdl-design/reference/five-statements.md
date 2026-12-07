# The five statements

Each block inside the pins is described by these five statements. For each: what it says, how
to write it in fw-hdl today, and what the lowering may do with it.

## 1. Boundary relation

**Says**: what crosses the block's boundary, as operations or tokens, and which relation the
lowering must preserve on it.

| Relation | Use when | Lowering may |
|---|---|---|
| E0 cycle-exact | only at pins, or where a requirement names a cycle | nothing |
| E1 in order, latency free | most internal interfaces: register access, events, requests | add stages, buffer, choose realization |
| E2 per-connection order + causal constraints | several streams, only some pairs ordered | interleave across streams |
| E3 protocol reordering | tagged responses | reorder within the protocol's rules |
| final image | bulk data movement compared by result | reorder, batch, overlap accesses |

**Write it as**: a method-level API on a port/export (`fw_port`/`fw_export`, std
`fw_put_if`/`fw_get_if`/`fw_reqrsp_if`/`fw_mem_if`), or a latency-insensitive bundle
(`fw_rv_if`). A bundle of scalar signals with hand-driven `valid`/`ready` is E0 no matter what
the document says.

**Do not**: describe the boundary as pins plus a timing diagram unless it is a pin.

## 2. Ordering relations

**Says**: each ordering rule an observer can see. Use these kinds (fw-hdl-sync
process-synthesis §6.2):

| Kind | Example | Enforcement element | Cost |
|---|---|---|---|
| aligned | i-th response pairs with i-th request | FIFO order | none |
| causal | status after the data it reports is written; interrupt after the acks | token from A's commit point to B's issue point | latency on B only |
| hazard | read after write to the same address | keyed tracking; stall or forward on match | only on collisions |
| reorder-then-restore | out-of-order units, tagged responses | tags + reorder buffer | buffer area |
| bounded staleness | progress readback during an operation | coarser write-back points | none |

Two further questions per rule:

- **Does it close a loop?** A rule whose completion gates the next issue (round trip, credit,
  "next chunk needs a new request") bounds throughput. All others only add latency. List the
  loops; they are where throughput is decided.
- **Where is it observed?** Enforce at the latest observable point: internally, streams may run
  out of step and be put back in order at the boundary.

**Write it as**: a table in the design document; in the source, the structure that enforces it
(per-port FIFO order, a drain token before an event, a re-validation at use). Until ordering
relations exist in the IR, the enforcement is hand-written, one place per relation, named after
the rule.

## 3. State with declared access

**Says**: for each piece of state, who writes it, who reads it, and how.

| Pattern | Meaning | Storage the lowering may choose |
|---|---|---|
| continuous | logic reads it every cycle (enables, priorities, masks) | flops |
| sampled | read at an event (eg the granted channel's config at grant) | flops, latch array, SRAM; read stages before the event's use |
| indexed | one entry at a time | latch array / SRAM, 1R1W with arbitration |
| software only | read/written only through the register interface | any; latency free |
| local | process locals (counters in a `run()` loop) | registers chosen by the schedule |

Also state **write-back granularity** (per word, per chunk, at completion) and **visibility**
(when a write must be seen by which reader: "the next grant", "sampled with the token").

**Write it as**: a field table in the design document. In the source today: group fields by
pattern (a continuous struct, an indexed array, process locals) so that changing storage touches
one place. Do not export every field as a wire to every consumer.

**Smell**: an N-way mux copying one entry of per-instance state into a consumer ("snapshot") is
indexed access written as parallel access.

## 4. Pure functions

**Says**: the computation, without stage boundaries. Decode, arbitration select, address
generation, reduction trees (interrupt OR), comparisons, last-element detection.

**Write it as**: SV functions (package or class) called from the process or sync code; inside
sync code, `comb()` logic or a region (datapath only, no `valid`/`ready`/stall logic). Keep
loop-carried recurrences (address update, count/compare) as named functions so the lowering
can compute them ahead.

**Lowering may**: place registers in the function; the check is equivalence against the
collapsed function (all stages removed).

## 5. Cancellation

**Says**: what an abort (stop, error, channel reset, flush) means for everything in flight.

Write it as an ordered list:

1. when no new work is issued on behalf of the aborted operation;
2. what is dropped (queued jobs, buffered data, run-ahead decisions, queued events);
3. what must complete (bus cycles that cannot be aborted mid-protocol);
4. what becomes visible, and causal after what (error status after the drain);
5. what the observer may see as the result (eg "a prefix of the reference's image").

Relaxing timing adds things in flight, so cancellation grows with every relaxed schedule. It is
also where references are commonly wrong; test it under random delays and stall injection.

## Processes

Sequential algorithms (a transfer loop, a protocol engine) are R3 processes: `run()` calling
APIs through ports, no clock waits (the subset fe-sv lowers; see lowering-status). Overlap
(reader ahead of writer) is an elastic edge between two processes; prefer one source with the
edge over hand-written serial and overlapped variants.

Module form (fw-hdl-sync module-intent): an untimed `always` calling tasks on a kit interface
modport is the same R3 process; kit interfaces in place of scalar handshake ports state the
boundary.
