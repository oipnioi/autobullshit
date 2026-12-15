import json
import os
import tempfile
import unittest
from unittest.mock import patch

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.accounts.settings import UNREADABLE, _read_json, _write_json  # noqa: E402
from src.dailytasks.runner import DailySet  # noqa: E402


class TestJsonAtomic(unittest.TestCase):
    def test_write_and_read_json_retries_on_permission_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            _write_json(path, {"a": 1})
            self.assertEqual(_read_json(path, {}), {"a": 1})

            real_open = open
            calls = {"n": 0}

            def flaky_open(file, mode="r", *args, **kwargs):
                if file == path and "r" in mode and calls["n"] < 2:
                    calls["n"] += 1
                    raise PermissionError("locked")
                return real_open(file, mode, *args, **kwargs)

            with patch("builtins.open", side_effect=flaky_open), patch("time.sleep"):
                data = _read_json(path, {})
            self.assertEqual(data, {"a": 1})
            self.assertNotEqual(data, UNREADABLE)

    def test_daily_set_handles_non_dict_status_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            status_file = os.path.join(tmp, "status.json")
            with open(status_file, "w", encoding="utf-8") as f:
                json.dump(["not", "a", "dict"], f)

            ds = DailySet(status_file, logger=lambda *_: None)
            self.assertTrue(ds.should_perform_daily_set())
            ds.mark_as_completed()
            self.assertFalse(ds.should_perform_daily_set())


if __name__ == "__main__":
    unittest.main()
