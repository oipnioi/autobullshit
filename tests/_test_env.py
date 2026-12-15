import os
import sys
import types
from unittest.mock import MagicMock

_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_TESTS_DIR, ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

os.environ["USERPROFILE"] = os.path.join(_TESTS_DIR, ".tmp_appdata")
os.environ["HOME"] = os.path.join(_TESTS_DIR, ".tmp_appdata")


def ensure_stub_modules():
    """Stub optional third-party runtime packages if not installed in stdlib env."""
    for mod_name in (
        "requests",
        "requests.exceptions",
        "selenium",
        "selenium.webdriver",
        "selenium.webdriver.edge",
        "selenium.webdriver.edge.options",
        "selenium.webdriver.edge.service",
        "selenium.webdriver.common",
        "selenium.webdriver.common.by",
        "selenium.webdriver.common.keys",
        "selenium.webdriver.common.action_chains",
        "selenium.webdriver.common.actions",
        "selenium.webdriver.common.actions.action_builder",
        "selenium.webdriver.common.actions.pointer_input",
        "selenium.webdriver.support",
        "selenium.webdriver.support.ui",
        "selenium.webdriver.support.expected_conditions",
        "selenium.common",
        "selenium.common.exceptions",
        "webview",
        "pystray",
        "PIL",
        "PIL.Image",
    ):
        if mod_name not in sys.modules:
            mod = types.ModuleType(mod_name)
            setattr(mod, "__path__", [])
            if mod_name == "requests":

                class RequestException(Exception):
                    pass

                setattr(mod, "RequestException", RequestException)
                setattr(mod, "get", MagicMock())
                setattr(mod, "post", MagicMock())
            elif mod_name == "requests.exceptions":
                setattr(
                    mod, "RequestException", sys.modules["requests"].RequestException
                )
            elif mod_name == "selenium.webdriver.edge.options":
                setattr(mod, "Options", MagicMock)
            elif mod_name == "selenium.webdriver.edge.service":
                setattr(mod, "Service", MagicMock)
            elif mod_name == "selenium.webdriver.common.by":
                setattr(mod, "By", MagicMock())
            elif mod_name == "selenium.webdriver.common.keys":
                setattr(mod, "Keys", MagicMock())
            elif mod_name == "selenium.webdriver.common.action_chains":
                setattr(mod, "ActionChains", MagicMock)
            elif mod_name == "selenium.webdriver.common.actions.action_builder":
                setattr(mod, "ActionBuilder", MagicMock)
            elif mod_name == "selenium.webdriver.common.actions.pointer_input":
                setattr(mod, "PointerInput", MagicMock)
            elif mod_name == "selenium.webdriver.support.ui":
                setattr(mod, "WebDriverWait", MagicMock)
            elif mod_name == "selenium.webdriver.support.expected_conditions":
                setattr(mod, "presence_of_element_located", MagicMock())
                setattr(mod, "element_to_be_clickable", MagicMock())
                setattr(mod, "visibility_of_element_located", MagicMock())
            elif mod_name == "selenium.common.exceptions":

                class WebDriverException(Exception):
                    pass

                class TimeoutException(WebDriverException):
                    pass

                class NoSuchElementException(WebDriverException):
                    pass

                setattr(mod, "WebDriverException", WebDriverException)
                setattr(mod, "TimeoutException", TimeoutException)
                setattr(mod, "NoSuchElementException", NoSuchElementException)
            sys.modules[mod_name] = mod
