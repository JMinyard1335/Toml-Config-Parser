import pytest
from pathlib import Path

from config_parser import ConfigManager, INVALID_FILE, FILE_PARSE_ERROR, FILE_NOT_FOUND


VALID_TOML = """
title = "TermDash"

[modules.clock]
enabled = true

[modules.todo]
enabled = false

[modules.weather]
enabled = true
"""

INVALID_TOML = """
title = "TermDash"
[modules.clock
enabled = true
"""


@pytest.fixture
def cm(tmp_path, monkeypatch):
    """Create a ConfigManager object without running __init__."""
    obj = ConfigManager.__new__(ConfigManager)

    obj.app_name = "TermDash"
    obj.config_file = "config.toml"
    obj.default_config = tmp_path / "default.toml"
    obj.enabled_modules = []
    obj.config = {}
    obj.bak_config = {}

    # fake validation always true unless overridden
    obj.validateConfigFile = lambda path: True

    return obj


def test_load_valid_config_loads_dict_and_sets_enabled_modules(cm, tmp_path):
    config_path = tmp_path / "config.toml"
    config_path.write_text(VALID_TOML)

    config = cm.load(config_path)

    assert isinstance(config, dict)
    assert "modules" in config
    assert cm.config == config

    # should detect enabled modules
    assert "clock" in cm.enabled_modules
    assert "weather" in cm.enabled_modules
    assert "todo" not in cm.enabled_modules


def test_load_empty_modules_table_results_in_no_enabled_modules(cm, tmp_path):
    config_path = tmp_path / "config.toml"
    config_path.write_text('title="Test"\n')

    config = cm.load(config_path)

    assert isinstance(config, dict)
    assert cm.enabled_modules == []


def test_load_invalid_toml_exits_with_parse_error(cm, tmp_path):
    config_path = tmp_path / "config.toml"
    config_path.write_text(INVALID_TOML)

    with pytest.raises(SystemExit) as exc:
        cm.load(config_path)

    assert exc.value.code == FILE_PARSE_ERROR


def test_load_validation_failure_exits_invalid_file(cm, tmp_path):
    config_path = tmp_path / "config.toml"
    config_path.write_text(VALID_TOML)

    # force validation failure
    cm.validateConfigFile = lambda path: False

    with pytest.raises(SystemExit) as exc:
        cm.load(config_path)

    assert exc.value.code == INVALID_FILE


def test_load_missing_file_creates_new_config_and_loads_it(cm, tmp_path):
    config_path = tmp_path / "config.toml"

    def fake_create_new_config(path: Path) -> bool:
        path.write_text(VALID_TOML)
        return True

    cm.createNewConfig = fake_create_new_config

    config = cm.load(config_path)

    assert isinstance(config, dict)
    assert "modules" in config
    assert "clock" in cm.enabled_modules


def test_load_missing_file_create_new_config_failure_exits(cm, tmp_path):
    config_path = tmp_path / "config.toml"

    cm.createNewConfig = lambda path: False

    with pytest.raises(SystemExit) as exc:
        cm.load(config_path)

    assert exc.value.code == FILE_NOT_FOUND
