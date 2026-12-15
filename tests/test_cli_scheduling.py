import unittest
from unittest.mock import MagicMock, patch

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

import AutoRewarder_CLI as cli  # noqa: E402
from src.api import AutoRewarderAPI  # noqa: E402


class TestCliScheduling(unittest.TestCase):
    def test_rebuild_account_context_in_memory_does_not_write_settings(self):
        api = AutoRewarderAPI.__new__(AutoRewarderAPI)
        api.account_manager = MagicMock()
        api.account_manager.current_id.return_value = "acc_default"
        api.hide_browser = True
        api.log = MagicMock()
        api._active_account_id = None

        with patch("src.api.edge_profile_path", return_value="C:/tmp/profile"), patch(
            "src.api.AccountMetaManager"
        ) as mock_meta_cls, patch("src.api.HistoryManager"), patch(
            "src.api.DailySet"
        ), patch(
            "src.api.StatsManager"
        ), patch(
            "src.api.DriverManager"
        ), patch(
            "src.api.SearchEngine"
        ):
            mock_meta_cls.return_value.get_dashboard_variant.return_value = "new"
            api._rebuild_account_context(account_id="acc_cli")

        api.account_manager.select.assert_not_called()
        self.assertEqual(api._active_account_id, "acc_cli")
        mock_meta_cls.assert_called_once_with("acc_cli")

    def test_run_scheduled_preserves_flags_and_records_session_once(self):
        api = MagicMock()
        api._session_counts = {"pc": 0, "mobile": 0, "cards": 0, "earn": 0, "quests": 0}
        api._daily_set_attempted = False
        api._visual_search_attempted = False
        api.global_settings.get_star_prompt_state.return_value = {
            "star_prompt_status": "none"
        }
        api.global_settings.register_successful_run.return_value = {
            "star_prompt_status": "none"
        }

        def fake_main(pc, mobile=0, **kwargs):
            api._session_counts["pc"] += pc
            api._session_counts["mobile"] += mobile

        api.main.side_effect = fake_main
        logs = []

        with patch("AutoRewarder_CLI.time.sleep"):
            cli._run_scheduled(
                api,
                pc=12,
                mobile=0,
                duration_hours=1.0,
                queries_per_hour=60,
                account_log=logs.append,
            )

        self.assertGreaterEqual(api.main.call_count, 2)
        for call in api.main.call_args_list:
            self.assertFalse(call.kwargs.get("allow_advanced_schedule", True))
            self.assertFalse(call.kwargs.get("reset_session", True))
            self.assertFalse(call.kwargs.get("record_session", True))

        api._record_session_stats.assert_called_once()
        api.global_settings.register_successful_run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
