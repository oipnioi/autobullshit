import threading
import unittest
from unittest.mock import MagicMock

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.api import AutoRewarderAPI  # noqa: E402


class TestDriverLifecycle(unittest.TestCase):
    def _make_api(self):
        api = AutoRewarderAPI.__new__(AutoRewarderAPI)
        api._run_lock = threading.Lock()
        api._balance_lock = threading.Lock()
        api._stop_event = threading.Event()
        api._webview_window = None
        api.is_driver_loading = False
        api.log = MagicMock()
        api._set_stats_loading = MagicMock()
        api.account_manager = MagicMock()
        api.account_manager.current_id.return_value = "acc1"
        api.account_manager.get_current.return_value = {"id": "acc1", "label": "Test"}
        api.account_meta = MagicMock()
        api.account_meta.is_first_setup_done.return_value = True
        api.driver_manager = MagicMock()
        api.stats = MagicMock()
        return api

    def test_refresh_balance_refuses_when_run_lock_held(self):
        api = self._make_api()
        api._run_lock.acquire()
        try:
            res = api.refresh_balance()
        finally:
            api._run_lock.release()
        self.assertEqual(res, {"ok": False, "error": "busy"})
        api.driver_manager.setup_driver.assert_not_called()

    def test_load_driver_in_background_skips_when_run_lock_held(self):
        api = self._make_api()
        api._run_lock.acquire()
        try:
            api.load_driver_in_background()
        finally:
            api._run_lock.release()
        api.driver_manager.setup_driver.assert_not_called()

    def test_first_setup_refuses_when_run_lock_held(self):
        api = self._make_api()
        api._run_lock.acquire()
        try:
            ok = api._run_first_setup_for_current()
        finally:
            api._run_lock.release()
        self.assertFalse(ok)
        api.driver_manager.setup_driver.assert_not_called()


if __name__ == "__main__":
    unittest.main()
