<p align="center"><img src="assets/logo.png" alt="Blood Flow" width="280"></p>

# Blood Flow

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Flow speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads one automated market maker pool (amm_info) — XRP against one issued currency — from a public node and returns its state in a normalized shape with provenance. The spell speaks exactly one method, `amm_info`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_flow fixtures/policy-testnet.txt FOO rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU
FLOW amm_account=rMk3ixPuJk3tuStmB1y86EfFzqthm6eeBN xrp_drops=50000000 xrp=50.000000 iou=400|FOO|rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU lp=141421.3562373095 trading_fee=500
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=795042 retrieved_unix=1798243622 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live read**: the cross-check compares the spell's live line for the fixture pool against a control fetched in the same run, exactly, and proves the missing-pool case earns the node's own ammNotFound from spell and control alike.

## Caller

`flow.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 flow.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_flow`, 1,846,144 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture (the fixture pool's real amm_info response, captured 2026-12-25) and the spell rendered it whole
- Live run: the spell read the fixture pool from the live node and matched the control exactly; a pool that does not exist earned the node's own ammNotFound, rendered verbatim
- Cross-check: `flow.py check` — **AGREE** on all 4 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
