import threading
import time
import unittest
from unittest.mock import MagicMock

from tests._test_env import ensure_stub_modules

ensure_stub_modules()

from src.search.engine import SearchEngine  # noqa: E402


class TestSearchEngineStop(unittest.TestCase):
    def test_perform_searches_interrupts_delay_immediately_on_stop(self):
        engine = SearchEngine(logger=MagicMock(), history=None)
        driver = MagicMock()
        stop_event = threading.Event()

        def trigger_stop():
            time.sleep(0.05)
            stop_event.set()

        t = threading.Thread(target=trigger_stop, daemon=True)
        t.start()

        start = time.monotonic()
        result = engine.perform_searches(
            driver,
            ["query1"],
            search_delay_range=(2.0, 2.0),
            stop_event=stop_event,
        )
        elapsed = time.monotonic() - start

        self.assertEqual(result, 0)
        self.assertLess(elapsed, 1.0)


if __name__ == "__main__":
    unittest.main()
