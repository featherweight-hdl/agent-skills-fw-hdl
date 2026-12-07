# <ip> design intent

<!-- Template from the fw-hdl-design skill. Replace <...>; delete guidance comments when filled.
Every fixed cycle in this document cites the requirement that needs it. -->

Status: <draft / reviewed (date, by)>. Requirements: <spec or equivalence contract, with link>.

## Pins

<!-- The only place cycles are real. One row per pin group. -->

| Pin group | Cycle shape | Kit / adapter |
|---|---|---|
| <eg bus slave pins> | <protocol> | <fw-proto-* component> |

## Blocks

<!-- One subsection per block inside the pins. -->

### <block>

- **Boundary**: <operations/tokens crossing; relation E1 / E2 / E3 / final image; requirement>
- **Ordering**: <rules that involve this block; see the ordering table>
- **State**: <fields, writers, readers, access pattern; write-back granularity; visibility>
- **Functions**: <pure functions; loop-carried recurrences named>
- **Cancellation**: <what abort means here, or "none">
- **Fixed cycles**: <each with the requirement that needs it, or "none">
- **Written today as**: <construct; hand realization + debt if the intended construct does not lower>

## State

| Field / group | Writers | Readers | Pattern | Write-back | Storage today |
|---|---|---|---|---|---|
| <...> | <...> | <...> | continuous / sampled / indexed / software only / local | <...> | <...> |

## Ordering relations

| Rule | Kind | Enforcement element | Closes a loop? | Check |
|---|---|---|---|---|
| <rule id: text> | aligned / causal / hazard / reorder-restore / bounded staleness | <...> | <yes: which / no> | <bench check> |

## Cancellation

<!-- Per abort source: issue stop point; dropped; completing; made visible (causal after what);
allowed result. -->

## Schedules

| Schedule | Choices | Purpose |
|---|---|---|
| ref | <reproduces reference/spec timing> | timing oracle |
| <relaxed> | <eg registered register access, run-ahead arbitration, array store> | PPA |

## Lowering status and debt

| Intent | Intended construct | Lowers? | Hand realization (behind the same interface) |
|---|---|---|---|

## Verification

<!-- Contract-level bench; stall injection on every elastic edge; checks added by relaxations
(stale decisions, cancellation, store arbitration, event order, staleness). -->

## Opportunities

| Smell | Where | Pins today | Relaxed form | Payoff | Cost | Needs |
|---|---|---|---|---|---|---|
