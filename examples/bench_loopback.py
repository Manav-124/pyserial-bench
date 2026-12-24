"""Bounded, repeatable binary loopback check for serial diagnostics.

SPDX-License-Identifier: BSD-3-Clause
"""
import argparse
import json
import math
import sys
import time

import serial


def check_loopback(port, rounds=5, size=32):
    """Report data integrity, timeout/short transfers and per-round latency.

    The caller owns the dedicated, already-open port and sets its timeouts.
    """
    if not (1 <= rounds <= 1000 and 1 <= size <= 1024):
        raise ValueError("rounds must be 1..1000 and size 1..1024")
    checks = []
    for sequence in range(rounds):
        # Include non-printable values to catch text-mode corruption.
        payload = bytes((sequence * 31 + i * 17) % 256 for i in range(size))
        start = time.monotonic()
        written = port.write(payload)
        received = port.read(size) if written == size else b""
        elapsed = (time.monotonic() - start) * 1000
        if written != size:
            reason = "short_write"
        elif len(received) != size:
            reason = "short_read"
        elif received != payload:
            reason = "data_mismatch"
        else:
            reason = "pass"
        checks.append({"round": sequence + 1, "sent": written, "received": len(received),
                       "elapsed_ms": round(elapsed, 3), "result": reason})
        if reason != "pass":
            # A late response may contaminate the next transaction. Stop here.
            break
    return {"requested_rounds": rounds, "completed_rounds": len(checks),
            "passed": len(checks) == rounds and all(c["result"] == "pass" for c in checks),
            "checks": checks}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="loop://", help="loop:// or an explicitly connected test port")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--rounds", type=int, default=5)
    parser.add_argument("--size", type=int, default=32)
    parser.add_argument("--timeout", type=float, default=1.0, help="Read/write timeout in seconds")
    args = parser.parse_args(argv)
    if not (1 <= args.rounds <= 1000 and 1 <= args.size <= 1024 and args.baud > 0
            and math.isfinite(args.timeout) and 0 < args.timeout <= 10):
        parser.error("invalid size, rounds, baud or timeout")
    if "://" in args.port and args.port != "loop://":
        parser.error("use loop:// or a dedicated local serial port")
    try:
        with serial.serial_for_url(args.port, baudrate=args.baud, timeout=args.timeout,
                                   write_timeout=args.timeout) as port:
            report = check_loopback(port, args.rounds, args.size)
        print(json.dumps(report, indent=2, allow_nan=False))
        return 0 if report["passed"] else 1
    except serial.SerialTimeoutException as exc:
        print(f"serial transfer timed out: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"serial diagnostic failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
