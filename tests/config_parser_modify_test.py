import pytest
import tomllib
import copy
from pathlib import Path

from config_parser import ConfigManager


@pytest.fixture
def cm():
    """Create ConfigManager object without running __init__."""
    obj = ConfigManager.__new__(ConfigManager)
    obj.enabled_modules = []
    obj.bak_config = {}

    # start with a valid config
    obj.config = {
        "theme": {"mode": "dark"},
        "colors": {"primary": "#ffffff"},
        "modules": {
            "clock": {"enabled": True, "format": "12hr"},
            "todo": {"enabled": False}
        }
    }

    return obj


# ------------------------
# modify() tests
# ------------------------

def test_modify_changes_existing_key(cm):
    result = cm.modify("theme", "mode", "light")

    assert result is True
    assert cm.config["theme"]["mode"] == "light"


def test_modify_returns_false_if_table_missing(cm):
    result = cm.modify("missing", "mode", "light")

    assert result is False


def test_modify_returns_false_if_key_missing(cm):
    result = cm.modify("theme", "missing_key", "light")

    assert result is False
    assert "missing_key" not in cm.config["theme"]


def test_modify_returns_false_if_table_not_dict(cm):
    cm.config["theme"] = "bad_table"

    result = cm.modify("theme", "mode", "light")

    assert result is False
    assert cm.config["theme"] == "bad_table"


def test_modify_rolls_back_if_value_not_serializable(cm):
    original = copy.deepcopy(cm.config)

    result = cm.modify("theme", "mode", {1, 2, 3})  # set is invalid in TOML

    assert result is False
    assert cm.config == original


# ------------------------
# modifyModule() tests
# ------------------------

def test_modifymodule_changes_existing_key(cm):
    result = cm.modifyModule("clock", "format", "24hr")

    assert result is True
    assert cm.config["modules"]["clock"]["format"] == "24hr"


def test_modifymodule_returns_false_if_modules_missing(cm):
    cm.config.pop("modules")

    result = cm.modifyModule("clock", "format", "24hr")

    assert result is False


def test_modifymodule_returns_false_if_module_missing(cm):
    result = cm.modifyModule("weather", "enabled", True)

    assert result is False


def test_modifymodule_returns_false_if_key_missing(cm):
    result = cm.modifyModule("clock", "missing_key", "value")

    assert result is False
    assert "missing_key" not in cm.config["modules"]["clock"]


def test_modifymodule_returns_false_if_modules_not_dict(cm):
    cm.config["modules"] = "bad_modules"

    result = cm.modifyModule("clock", "format", "24hr")

    assert result is False
    assert cm.config["modules"] == "bad_modules"


def test_modifymodule_returns_false_if_module_table_not_dict(cm):
    cm.config["modules"]["clock"] = "bad_module_table"

    result = cm.modifyModule("clock", "format", "24hr")

    assert result is False
    assert cm.config["modules"]["clock"] == "bad_module_table"


def test_modifymodule_rolls_back_if_value_not_serializable(cm):
    original = copy.deepcopy(cm.config)

    result = cm.modifyModule("clock", "format", {1, 2, 3})

    assert result is False
    assert cm.config == original


# ------------------------
# regression test: config stays TOML valid after modifications
# ------------------------

def test_config_is_valid_toml_after_successful_modify(cm, tmp_path):
    config_path = tmp_path / "config.toml"

    assert cm.modify("theme", "mode", "light") is True
    assert cm.modifyModule("clock", "format", "24hr") is True

    # write out config using tomli_w to ensure it can serialize
    import tomli_w
    config_path.write_text(tomli_w.dumps(cm.config))

    # load back with tomllib to ensure valid TOML
    with open(config_path, "rb") as f:
        loaded = tomllib.load(f)

    assert loaded["theme"]["mode"] == "light"
    assert loaded["modules"]["clock"]["format"] == "24hr"
