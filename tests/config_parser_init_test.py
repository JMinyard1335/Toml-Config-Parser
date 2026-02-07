import os
from pathlib import Path
import pytest

from config_parser import ConfigManager 


VALID_TOML = """
title = "TermDash"

[modules.clock]
enabled = true

[modules.todo]
enabled = false
"""


def test_init_creates_dirs_and_copies_default_config(tmp_path, monkeypatch):
    # Force platformdirs to use tmp_path instead of real system dirs
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config_home"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data_home"))

    # Create a default config file
    default_cfg = tmp_path / "default.toml"
    default_cfg.write_text(VALID_TOML)

    # Act
    cm = ConfigManager(
        config_file="config.toml",
        default_config=default_cfg,
        app_name="TermDash"
    )

    # Assert: basic attribute values
    assert cm.app_name == "TermDash"
    assert cm.config_file == "config.toml"
    assert cm.default_config == default_cfg

    # Assert: dirs exist
    assert cm.data_dir.exists()
    assert cm.data_dir.is_dir()

    assert cm.config_dir.exists()
    assert cm.config_dir.is_dir()

    # Assert: config file exists in config dir
    config_path = cm._construct_config_path()
    assert config_path.exists()
    assert config_path.is_file()

    # Assert: default config was copied into data dir
    copied_default = cm.data_dir / default_cfg.name
    assert copied_default.exists()
    assert copied_default.is_file()

    # Assert: config was loaded and backup was created
    assert isinstance(cm.config, dict)
    assert isinstance(cm.bak_config, dict)

    # Assert: backup matches initial config
    assert cm.config == cm.bak_config

    # Assert: backup is NOT the same object (no aliasing)
    assert cm.config is not cm.bak_config


def test_init_raises_if_default_config_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config_home"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data_home"))

    missing_default = tmp_path / "missing_default.toml"

    with pytest.raises(FileNotFoundError):
        ConfigManager(
            config_file="config.toml",
            default_config=missing_default,
            app_name="TermDash"
        )


def test_init_creates_config_from_default_if_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config_home"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data_home"))

    default_cfg = tmp_path / "default.toml"
    default_cfg.write_text(VALID_TOML)

    cm = ConfigManager(
        config_file="config.toml",
        default_config=default_cfg,
        app_name="TermDash"
    )

    config_path = cm._construct_config_path()

    # Config file should exist and match default contents
    assert config_path.read_text() == default_cfg.read_text()
