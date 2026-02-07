import pytest
from config_parser import ConfigManager


@pytest.fixture
def cm():
    """Create ConfigManager object without running __init__."""
    obj = ConfigManager.__new__(ConfigManager)
    obj.config = {}
    obj.bak_config = {}
    obj.enabled_modules = []
    return obj


def test_add_creates_missing_table(cm):
    cm.add("theme", "mode", "dark")

    assert "theme" in cm.config
    assert cm.config["theme"]["mode"] == "dark"


def test_add_updates_existing_key(cm):
    cm.config = {"theme": {"mode": "light"}}

    cm.add("theme", "mode", "dark")

    assert cm.config["theme"]["mode"] == "dark"


def test_add_does_not_modify_if_table_is_not_dict(cm):
    cm.config = {"theme": "not_a_dict"}
    original = cm.config.copy()

    cm.add("theme", "mode", "dark")

    assert cm.config == original


def test_add_rolls_back_if_value_not_toml_serializable(cm):
    cm.config = {"theme": {"mode": "dark"}}
    original = {"theme": {"mode": "dark"}}

    cm.add("theme", "bad", {1, 2, 3})  # set is not TOML serializable

    assert cm.config == original


def test_addmodule_creates_modules_table(cm):
    cm.addModule("clock", "enabled", True)

    assert "modules" in cm.config
    assert isinstance(cm.config["modules"], dict)


def test_addmodule_creates_missing_module(cm):
    cm.addModule("clock", "enabled", True)

    assert "clock" in cm.config["modules"]
    assert cm.config["modules"]["clock"]["enabled"] is True


def test_addmodule_updates_existing_module_key(cm):
    cm.config = {"modules": {"clock": {"enabled": False}}}

    cm.addModule("clock", "enabled", True)

    assert cm.config["modules"]["clock"]["enabled"] is True


def test_addmodule_does_not_modify_if_modules_not_dict(cm):
    cm.config = {"modules": "bad"}
    original = cm.config.copy()

    cm.addModule("clock", "enabled", True)

    assert cm.config == original


def test_addmodule_does_not_modify_if_module_table_not_dict(cm):
    cm.config = {"modules": {"clock": "bad"}}
    original = {"modules": {"clock": "bad"}}

    cm.addModule("clock", "enabled", True)

    assert cm.config == original


def test_addmodule_rolls_back_if_value_not_toml_serializable(cm):
    cm.config = {"modules": {"clock": {"enabled": True}}}
    original = {"modules": {"clock": {"enabled": True}}}

    cm.addModule("clock", "bad", {1, 2, 3})

    assert cm.config == original
