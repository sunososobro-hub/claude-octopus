import contextlib
import importlib.util
import io
import os
import pathlib
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("usage_analyze", os.path.join(HERE, "..", "scripts", "usage-analyze.py"))
ua = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ua)


def call(new, cached):
    return {"model": "m", "input": 0, "cache_write": new, "cache_read": cached}


class EntryFeeTest(unittest.TestCase):
    def check(self, first, path):
        out = io.StringIO()
        with mock.patch.object(ua, "_ENTRY_FEE_FILE", path), \
                mock.patch.object(ua, "find_session", return_value="x"), \
                mock.patch.object(ua, "parse_calls", return_value=[first]), \
                contextlib.redirect_stdout(out):
            ua.entry_fee_check()
        return out.getvalue()

    def test_cache_hits_do_not_move_the_fee(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "baseline.json"
            self.check(call(14000, 30000), path)
            self.assertEqual(self.check(call(44000, 0), path), "")

    def test_real_growth_still_alerts(self):
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d) / "baseline.json"
            self.check(call(14000, 30000), path)
            self.assertIn("Entry fee rose", self.check(call(24000, 30000), path))


if __name__ == "__main__":
    unittest.main()
