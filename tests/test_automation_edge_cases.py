import unittest
from unittest.mock import MagicMock, patch

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.dailytasks.card import RewardsCard  # noqa: E402
from src.search.engine import SearchEngine  # noqa: E402


class TestAutomationEdgeCases(unittest.TestCase):
    def test_rewards_card_click_handles_same_tab_navigation(self):
        driver = MagicMock()
        driver.window_handles = ["tab1"]
        urls = iter(["https://rewards.bing.com/", "https://www.bing.com/search?q=x"])
        type(driver).current_url = property(lambda self: next(urls))
        driver.execute_script.return_value = [100, 50]

        rc = RewardsCard(driver, logger=MagicMock())
        rc.pick_click_target = MagicMock(return_value=MagicMock())
        human = MagicMock()

        with patch("src.dailytasks.card.time.sleep"):
            ok = rc.click(MagicMock(), human, "tab1")

        self.assertTrue(ok)
        human.scroll_page.assert_called_once()
        driver.back.assert_called_once()

    def test_visual_search_no_results_on_search_url_retries_mission_url(self):
        engine = SearchEngine(logger=MagicMock(), history=None)
        driver = MagicMock()
        driver.current_url = "https://www.bing.com/rewards/mission"

        attempted_urls = []

        def fake_attempt(drv, hum, url, img, poll, stop_ev, navigate=True):
            attempted_urls.append(url)
            return "no results" if len(attempted_urls) == 1 else "done"

        with patch.object(
            engine, "_attempt_visual_search", side_effect=fake_attempt
        ), patch("src.search.engine.time.sleep"), patch(
            "src.search.engine.HumanBehavior"
        ):
            ok = engine.perform_visual_search(
                driver,
                __file__,
                entry_url="https://www.bing.com/rewards/mission",
                search_url="https://www.bing.com/images/search?q=test",
            )

        self.assertTrue(ok)
        self.assertEqual(
            attempted_urls,
            [
                "https://www.bing.com/images/search?q=test",
                "https://www.bing.com/rewards/mission",
            ],
        )


if __name__ == "__main__":
    unittest.main()
