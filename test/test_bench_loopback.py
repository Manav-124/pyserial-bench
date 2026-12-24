# SPDX-License-Identifier: BSD-3-Clause
import unittest

import serial
from examples.bench_loopback import check_loopback


class MockPort:
    def __init__(self, mode):
        self.mode = mode
        self.last = b""

    def write(self, payload):
        self.last = payload
        return len(payload) - 1 if self.mode == "short_write" else len(payload)

    def read(self, size):
        if self.mode == "short_read":
            return self.last[:-1]
        return bytes([self.last[0] ^ 1]) + self.last[1:]


class BenchLoopbackTests(unittest.TestCase):
    def test_virtual_serial_port(self):
        with serial.serial_for_url("loop://", timeout=0.2, write_timeout=0.2) as port:
            report = check_loopback(port, 4, 64)
        self.assertTrue(report["passed"])
        self.assertEqual(report["completed_rounds"], 4)

    def test_failures_abort_remaining_rounds(self):
        for mode in ("short_write", "short_read", "data_mismatch"):
            with self.subTest(mode=mode):
                report = check_loopback(MockPort(mode), 3, 8)
                self.assertFalse(report["passed"])
                self.assertEqual(report["completed_rounds"], 1)
                self.assertEqual(report["checks"][0]["result"], mode)

    def test_argument_bounds(self):
        for rounds, size in ((0, 32), (1001, 32), (1, 0), (1, 1025)):
            with self.subTest(rounds=rounds, size=size):
                with self.assertRaises(ValueError):
                    check_loopback(None, rounds, size)


if __name__ == "__main__":
    unittest.main()
