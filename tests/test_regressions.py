import json
import os
import tempfile
import threading
import unittest
from unittest.mock import MagicMock, patch

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.accounts.manager import AccountManager  # noqa: E402
from src.accounts.meta import AccountMetaManager  # noqa: E402
from src.accounts.settings import UNREADABLE  # noqa: E402
from src.api import AutoBullshitAPI  # noqa: E402
from src.dailytasks.runner import DailySet  # noqa: E402


class TestRegressions(unittest.TestCase):
    def test_account_manager_is_first_setup_done_and_migrate_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            meta_file = os.path.join(tmp, "meta.json")
            with open(meta_file, "w", encoding="utf-8") as f:
                json.dump({"first_setup_done": True}, f)

            mgr = AccountManager.__new__(AccountManager)
            with patch(
                "src.accounts.manager.account_meta_path", return_value=meta_file
            ):
                self.assertTrue(mgr._is_first_setup_done("acc1"))

    def test_daily_set_visual_search_status_methods(self):
        with tempfile.TemporaryDirectory() as tmp:
            status_file = os.path.join(tmp, "status.json")
            ds = DailySet(status_file, logger=lambda *_: None)

            self.assertTrue(ds.should_perform_visual_search())
            ds.mark_visual_search_as_completed()
            self.assertFalse(ds.should_perform_visual_search())

            ds.save_used_visual_search_images([1, 5, 30])
            self.assertEqual(ds.get_used_visual_search_images(), [1, 5, 30])

    def test_account_meta_unreadable_does_not_overwrite_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            meta_file = os.path.join(tmp, "meta.json")
            with open(meta_file, "w", encoding="utf-8") as f:
                json.dump({"first_setup_done": True}, f)

            meta_mgr = AccountMetaManager.__new__(AccountMetaManager)
            meta_mgr.account_id = "acc1"
            meta_mgr.path = meta_file

            with patch("src.accounts.meta.account_dir", return_value=tmp), patch(
                "src.accounts.meta._read_json", return_value=UNREADABLE
            ), patch.object(meta_mgr, "save_meta") as mock_save:
                res = meta_mgr.get_meta()

            mock_save.assert_not_called()
            self.assertFalse(res["first_setup_done"])

    def test_api_stop_driver_sets_stop_event_and_quits_driver(self):
        api = AutoBullshitAPI.__new__(AutoBullshitAPI)
        api._stop_event = threading.Event()
        mock_driver = MagicMock()
        api._driver = mock_driver

        api.stop_driver()

        self.assertTrue(api._stop_event.is_set())
        mock_driver.quit.assert_called_once()
        self.assertIsNone(api._driver)

    def test_first_setup_releases_run_lock_when_setup_driver_raises(self):
        api = AutoBullshitAPI.__new__(AutoBullshitAPI)
        api._run_lock = threading.Lock()
        api.log = MagicMock()
        api.account_manager = MagicMock()
        api.account_manager.get_current.return_value = {"id": "acc1", "label": "Test"}
        api.account_meta = MagicMock()
        api.driver_manager = MagicMock()
        api.driver_manager.setup_driver.side_effect = RuntimeError("boom")

        with patch("src.api.edge_policy.get_current_value", return_value=None), patch(
            "src.api.edge_policy.is_supported", return_value=False
        ):
            ok = api._run_first_setup_for_current()

        self.assertFalse(ok)
        self.assertFalse(api._run_lock.locked())

    def test_main_logs_error_and_releases_lock_on_unexpected_exception(self):
        api = AutoBullshitAPI.__new__(AutoBullshitAPI)
        api._run_lock = threading.Lock()
        api._stop_event = threading.Event()
        api._webview_window = MagicMock()
        api._active_account_id = "acc1"
        api.account_manager = MagicMock()
        api.account_manager.current_id.return_value = "acc1"
        api.account_meta = MagicMock()
        api.account_meta.is_first_setup_done.return_value = True
        api.account_meta.get_schedule.return_value = {}
        api.global_settings = MagicMock()
        api.global_settings.get_manual_search_delay.return_value = (4.0, 10.0)
        api.log = MagicMock()
        api._record_session_stats = MagicMock()
        api.stop_driver = MagicMock()
        api._run_phase = MagicMock(side_effect=RuntimeError("gdown metadata missing"))

        api.main(10, 0)

        self.assertFalse(api._run_lock.locked())
        api._webview_window.evaluate_js.assert_any_call("enable_start_button()")
        logged = " ".join(str(c.args[0]) for c in api.log.call_args_list)
        self.assertIn("[ERROR]", logged)

    def test_build_queries_falls_back_when_humanize_queries_raises(self):
        api = AutoBullshitAPI.__new__(AutoBullshitAPI)
        api.log = MagicMock()
        api.global_settings = MagicMock()
        api.global_settings.get_llm_config.return_value = {"use_llm_queries": False}
        api.search_engine = MagicMock()
        api.search_engine.load_queries_from_json.return_value = ["q1", "q2"]

        with patch("src.utils.humanize_queries", side_effect=RuntimeError("no gdown")):
            queries = api._build_queries(2)

        self.assertEqual(queries, ["q1", "q2"])
        logged = " ".join(str(c.args[0]) for c in api.log.call_args_list)
        self.assertIn("[WARNING]", logged)

    def test_pyinstaller_specs_include_gdown_metadata(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        for spec_name in ("autobullshit.spec", "autobullshit_portable.spec"):
            with open(os.path.join(root, spec_name), "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("copy_metadata", content)
            self.assertIn("copy_metadata('gdown')", content)


if __name__ == "__main__":
    unittest.main()
