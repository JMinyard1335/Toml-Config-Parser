import pytest
import tomllib
from pathlib import Path

from config_parser import ConfigManager


@pytest.fixture
def cm(tmp_path):
    """Create a ConfigManager instance without calling __init__."""
    obj = ConfigManager.__new__(ConfigManager)

    obj.config = {}
    obj.bak_config = {}
    obj.data_dir = tmp_path / "data"
    obj.config_dir = tmp_path / "config"
    obj.default_config = tmp_path / "default.toml"
    obj.config_file = "config.toml"

    obj.data_dir.mkdir()
    obj.config_dir.mkdir()

    return obj


def test_save_writes_valid_toml_file(cm, tmp_path):
    config_path = tmp_path / "config.toml"

    cm.config = {
        "title": "TermDash",
        "modules": {
            "clock": {"enabled": True},
            "todo": {"enabled": False},
        }
    }
    cm.bak_config = {"title": "backup"}

    result = cm.save(config_path)

    assert result is True
    assert config_path.exists()

    # Ensure file is valid TOML
    with open(config_path, "rb") as f:
        loaded = tomllib.load(f)

    assert loaded["title"] == "TermDash"
    assert loaded["modules"]["clock"]["enabled"] is True


def test_save_does_not_write_invalid_toml_and_restores_backup(cm, tmp_path):
    config_path = tmp_path / "config.toml"

    # Start with a valid backup
    cm.bak_config = {"title": "good"}

    # TOML does not support set objects -> tomli_w.dumps should fail validation
    cm.config = {"bad": {1, 2, 3}}

    result = cm.save(config_path)

    assert result is False
    assert cm.config == cm.bak_config
    assert not config_path.exists()


def test_save_returns_false_if_file_cannot_be_written(cm, tmp_path):
    # parent directory doesn't exist
    bad_path = tmp_path / "missing_dir" / "config.toml"

    cm.config = {"title": "TermDash"}
    cm.bak_config = {"title": "backup"}

    result = cm.save(bad_path)

    assert result is False
    assert not bad_path.exists()


def test_save_overwrites_existing_file(cm, tmp_path):
    config_path = tmp_path / "config.toml"

    # Create an existing file
    config_path.write_text('title="OLD"\n')

    cm.config = {"title": "NEW"}
    cm.bak_config = {"title": "backup"}

    result = cm.save(config_path)

    assert result is True

    with open(config_path, "rb") as f:
        loaded = tomllib.load(f)

    assert loaded["title"] == "NEW"
