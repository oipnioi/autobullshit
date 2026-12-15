import unittest
from unittest.mock import MagicMock, patch

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.api import AutoRewarderAPI  # noqa: E402


class TestSettingsApi(unittest.TestCase):
    def _make_api(self):
        api = AutoRewarderAPI.__new__(AutoRewarderAPI)
        api.account_manager = MagicMock()
        api.account_manager.exists.return_value = True
        api.account_manager.get.return_value = {"id": "acc1", "label": "Test"}
        api.log = MagicMock()
        api._sync_account_autostart = MagicMock()
        return api

    def test_set_schedule_preserves_last_triggered_date_when_unchanged(self):
        api = self._make_api()
        current_sched = {
            "enabled": True,
            "advancedScheduling": False,
            "runDuration": 3,
            "queriesPerHour": 10,
            "queries_pc": 30,
            "queries_mobile": 20,
            "run_time": "09:00",
            "last_triggered_date": "2026-12-15",
        }
        mock_meta = MagicMock()
        mock_meta.get_schedule.return_value = dict(current_sched)

        with patch("src.api.AccountMetaManager", return_value=mock_meta):
            ok = api.set_schedule("acc1", dict(current_sched))

        self.assertTrue(ok)
        mock_meta.set_schedule.assert_not_called()

    def test_set_schedule_clears_last_triggered_date_when_changed(self):
        api = self._make_api()
        current_sched = {
            "enabled": True,
            "advancedScheduling": False,
            "runDuration": 3,
            "queriesPerHour": 10,
            "queries_pc": 30,
            "queries_mobile": 20,
            "run_time": "09:00",
            "last_triggered_date": "2026-12-15",
        }
        mock_meta = MagicMock()
        mock_meta.get_schedule.return_value = dict(current_sched)

        updated = dict(current_sched)
        updated["queries_pc"] = 35
        with patch("src.api.AccountMetaManager", return_value=mock_meta):
            ok = api.set_schedule("acc1", updated)

        self.assertTrue(ok)
        mock_meta.set_schedule.assert_called_once()
        saved = mock_meta.set_schedule.call_args[0][0]
        self.assertIsNone(saved["last_triggered_date"])


if __name__ == "__main__":
    unittest.main()
