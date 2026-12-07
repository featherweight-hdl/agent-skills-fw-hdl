# Worked example: wb_dma

From the Featherweight-IP onboarding of the OpenCores Wishbone DMA (wb_dma, 2026-12). A
breakdown of a design that was written partly cycle-level, and its recast.

## The IP

Two Wishbone B3 interfaces (each a master + slave), 1-31 channels, priority + round-robin
arbitration per chunk, descriptors in memory, hardware request/ack handshake per channel, two
interrupt outputs, pass-through from one slave to the other interface's master when idle.

Contract (onboarding §3): register access, pass-through, req/ack and interrupts E1 (latency
free); engine traffic final image under ordering rules O1-O8; register readback during a
transfer bounded staleness (O7).

## The first design and its smells

The first design lifted only the transfer engine to a process (`run()` with `access()` calls on
two WB initiator ports). Register file, slaves, arbiter, handshake and interrupts were sync
(`step()`/`comb()`) "to match the reference", which the contract did not require.

Reference sky130 timing: worst reg-to-reg path = slave address → register read mux → read data
(5.80 ns at a 5.5 ns target); second path = engine state → pass-through select → slave data
output pin. About half of 1 987 flops are per-channel registers; clock power is half of total.

| Smell | Where | Contract needs | Relaxed form | Payoff |
|---|---|---|---|---|
| S1, S11 | slave decode + read mux + ack in fixed cycles | E1, latency free | register-access transaction; read stages at lowering | removes the worst path |
| S3, S4 | every register a flop, exported as `ch_cfg_t[N]`; N-way snapshot mux into the engine | wide fields read only at grant and by software | store: continuous control bits as flops; addresses, sizes, descriptor pointer, reload shadows indexed (latch array/SRAM) | largest area and clock-power lever |
| S8 | (reference) per-word counter update | O7 bounded staleness | per-chunk write-back | enables the indexed store |
| S7 | arbiter as a one-cycle function | O8 at chunk boundary | run-ahead grant, re-validated at the boundary | hides 4-cycle chunk turnaround; Fmax at 31 ch |
| S2 | one-cycle event signals engine → channel state | O1/O2/O6 causal | queued notifications | decouples blocks |
| S5 | pass-through select decoded from engine state | E1; only while idle | ownership flag per initiator; registered or combinational realization | removes the second path |
| S9 | `single` and `overlap` engine variants | final image | one source, elastic edge between reader and writer | one thing to verify |
| S14 | address update with wrap mask; count/compare per word | — | named functions, one word ahead | Fmax inside the engine |

## Ordering table (recast)

| Rule | Kind | Enforcement | Loop? |
|---|---|---|---|
| status/interrupt after every write of the chunk acked | causal | drain token from writer to event emit | no |
| one `dma_ack_o` per chunk, after its acks | causal + aligned | same token; FIFO per channel | **yes**: next chunk needs a new request |
| order and count on non-incrementing (peripheral) ranges | aligned | per-port FIFO order; no read past the granted chunk | no |
| write after its read | data dependence | by construction | no |
| descriptor used after 4 reads; size write-back acked before done | causal | token | no |
| readback progress monotonic | bounded staleness | per-chunk write-back | no |
| higher priority first at chunk boundary | — | re-validated run-ahead grant | no |

## Cancellation (recast)

STOP or a bus error: no new access once accepted; drop unissued jobs, buffered words and
run-ahead grants for the channel; let bus cycles in progress complete; then ERR visible and the
error event (causal after the drain); destination image a prefix of the reference's. The
reference itself got a version of this wrong (stop mid-chunk corrupted a word), found by a
random-delay run.

## Lessons

- "Cycle-level to match the reference" put five of seven blocks at R1 and carried both worst
  paths. The contract would have allowed all of them at E1.
- The smell list, mapped against measured paths, was the PPA opportunity list.
- The contract-level bench (pin monitors, final image, ordering checks on traces) carried over;
  only mutants and assertions written against internal signals needed rework.
