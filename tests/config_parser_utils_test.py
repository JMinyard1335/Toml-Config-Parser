import pytest
from pathlib import Path

from config_parser import ConfigManager


VALID_TOML = """
title = "TermDash"

[modules.clock]
enabled = true
"""


INVALID_TOML = """
title = "TermDash"
[modules.clock
enabled = true
"""


@pytest.fixture
def cm(tmp_path):
    """Create a ConfigManager object without running __init__."""
    obj = ConfigManager.__new__(ConfigManager)

    obj.app_name = "TermDash"
    obj.config_file = "config.toml"
    obj.config_dir = tmp_path / "config"
    obj.data_dir = tmp_path / "data"

    obj.config_dir.mkdir()
    obj.data_dir.mkdir()

    obj.default_config = tmp_path / "default.toml"

    return obj


def test_construct_config_path(cm):
    expected = cm.config_dir / cm.config_file
    assert cm._construct_config_path() == expected


def test_validate_config_file_valid(cm, tmp_path):
    config_path = tmp_path / "config.toml"
    config_path.write_text(VALID_TOML)

    assert cm.validateConfigFile(config_path) is True


def test_validate_config_file_invalid(cm, tmp_path):
    config_path = tmp_path / "bad.toml"
    config_path.write_text(INVALID_TOML)

    assert cm.validateConfigFile(config_path) is False


def test_validate_config_file_missing(cm, tmp_path):
    config_path = tmp_path / "missing.toml"
    assert cm.validateConfigFile(config_path) is False


def test_validate_config_str_valid(cm):
    assert cm.validateConfigStr(VALID_TOML) is True


def test_validate_config_str_invalid(cm):
    assert cm.validateConfigStr(INVALID_TOML) is False


def test_create_new_config_success(cm):
    # Put the default config inside the data dir
    default_copy = cm.data_dir / cm.default_config.name
    default_copy.write_text(VALID_TOML)

    config_path = cm.config_dir / "config.toml"

    assert cm.createNewConfig(config_path) is True
    assert config_path.exists()
    assert config_path.read_text() == VALID_TOML


def test_create_new_config_fails_if_default_missing(cm):
    config_path = cm.config_dir / "config.toml"

    assert cm.createNewConfig(config_path) is False
    assert not config_path.exists()
