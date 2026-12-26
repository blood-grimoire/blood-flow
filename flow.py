#!/usr/bin/env python3
"""Independent cross-check for Blood Flow.

A second implementation in Python of the render. It runs the
Blood binary against the court's Blood Mock (the recorded
fixture), against a denying policy, and against the live XRPL
testnet node with a control this script fetches itself. The
fixture pool changes only when this lane changes it, so the
live line must match the control exactly. A pool that does not
exist must earn the node's own ammNotFound from the spell,
verbatim.

Usage: python3 flow.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_flow")
PORT = 8919
NODE = "http://s.altnet.rippletest.net:51234/"
ISSUER = "rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU"


def render_xrp(drops: int) -> str:
    return f"{drops // 1_000_000}.{drops % 1_000_000:06d}"


def flow_line(result):
    a = result["amm"]
    return (f"FLOW amm_account={a['account']} xrp_drops={a['amount']} "
            f"xrp={render_xrp(int(a['amount']))} "
            f"iou={a['amount2']['value']}|{a['amount2']['currency']}|{a['amount2']['issuer']} "
            f"lp={a['lp_token']['value']} trading_fee={a['trading_fee']}")


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def pool(currency="FOO", issuer=ISSUER):
    return rpc({"method": "amm_info", "params": [{
        "asset": {"currency": "XRP"},
        "asset2": {"currency": currency, "issuer": issuer},
        "ledger_index": "validated"}]})["result"]


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=60)


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 flow.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-amm-info.json")))
    want = flow_line(recorded["result"])

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-amm-info.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", "FOO", ISSUER, lab_url])
        lines = proc.stdout.splitlines()
        rec_idx = recorded["result"].get("ledger_current_index") or recorded["result"].get("ledger_index")
        ok = (proc.returncode == 0 and len(lines) == 2 and lines[0] == want
              and kv(lines[1]).get("ledger_index") == str(rec_idx))
        results.append(report("lab fixture flow", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", "FOO", ISSUER, lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    control = pool()
    proc = run_spell(["fixtures/policy-testnet.txt", "FOO", ISSUER])
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and len(lines) == 2 and lines[0] == flow_line(control)
    results.append(report("live testnet flow", ok, f"stdout={proc.stdout!r}"))

    control = pool("BAR")
    proc = run_spell(["fixtures/policy-testnet.txt", "BAR", ISSUER])
    ok = (proc.returncode == 1 and "error" in control
          and proc.stdout.startswith(f"FLOW_ERROR error={control['error']}"))
    results.append(report("live missing pool word", ok,
                          f"stdout={proc.stdout!r} control={control.get('error')}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
