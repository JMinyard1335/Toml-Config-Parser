import copy
import pytest
import tomllib

from config_parser import ConfigManager, FILE_PARSE_ERROR


# -------------------------
# Helpers / Fixtures
# -------------------------

@pytest.fixture
def cm():
    """ConfigManager without __init__ (unit tests for in-memory behavior)."""
    obj = ConfigManager.__new__(ConfigManager)
    obj.config = {}
    obj._bak_config = {}
    return obj


# -------------------------
# Dot-path: get / exists
# -------------------------

def test_get_missing_returns_default(cm):
    assert cm.get("theme.mode", "light") == "light"


def test_get_existing_returns_value(cm):
    cm.config = {"theme": {"mode": "dark"}}
    assert cm.get("theme.mode") == "dark"


def test_exists_false_when_missing(cm):
    cm.config = {"theme": {"mode": "dark"}}
    assert cm.exists("theme.nope") is False


def test_exists_false_when_traversal_hits_non_dict(cm):
    cm.config = {"theme": "not_a_dict"}
    assert cm.exists("theme.mode") is False


# -------------------------
# set(): create, refuse invalid paths, rollback
# -------------------------

def test_set_creates_missing_tables(cm):
    assert cm.set("theme.mode", "dark") is True
    assert cm.config["theme"]["mode"] == "dark"


def test_set_updates_existing_key(cm):
    cm.config = {"theme": {"mode": "light"}}
    assert cm.set("theme.mode", "dark") is True
    assert cm.config["theme"]["mode"] == "dark"


def test_set_fails_if_path_has_no_dot(cm):
    cm.config = {}
    assert cm.set("theme", {"mode": "dark"}) is False
    assert cm.config == {}


def test_set_does_not_modify_if_intermediate_is_not_dict(cm):
    cm.config = {"theme": "not_a_dict"}
    original = copy.deepcopy(cm.config)

    assert cm.set("theme.mode", "dark") is False
    assert cm.config == original


def test_set_rolls_back_if_value_not_toml_serializable(cm):
    cm.config = {"theme": {"mode": "dark"}}
    original = copy.deepcopy(cm.config)

    assert cm.set("theme.bad", {1, 2, 3}) is False  # set not TOML-serializable
    assert cm.config == original


# -------------------------
# update(): only existing keys, rollback
# -------------------------

def test_update_succeeds_only_if_key_exists(cm):
    cm.config = {"theme": {"mode": "light"}}
    assert cm.update("theme.mode", "dark") is True
    assert cm.config["theme"]["mode"] == "dark"


def test_update_fails_if_parent_missing(cm):
    cm.config = {}
    original = copy.deepcopy(cm.config)

    assert cm.update("theme.mode", "dark") is False
    assert cm.config == original


def test_update_fails_if_key_missing(cm):
    cm.config = {"theme": {}}
    original = copy.deepcopy(cm.config)

    assert cm.update("theme.mode", "dark") is False
    assert cm.config == original


def test_update_rolls_back_on_invalid_toml(cm):
    cm.config = {"theme": {"mode": "dark"}}
    original = copy.deepcopy(cm.config)

    assert cm.update("theme.mode", {1, 2, 3}) is False
    assert cm.config == original


# -------------------------
# delete(): only existing keys, graceful failures
# -------------------------

def test_delete_existing_key(cm):
    cm.config = {"theme": {"mode": "dark"}}
    assert cm.delete("theme.mode") is True
    assert cm.config == {"theme": {}}


def test_delete_fails_gracefully_when_missing(cm):
    cm.config = {"theme": {"mode": "dark"}}
    original = copy.deepcopy(cm.config)

    assert cm.delete("theme.nope") is False
    assert cm.config == original


def test_delete_fails_if_parent_not_dict(cm):
    cm.config = {"theme": "not_a_dict"}
    original = copy.deepcopy(cm.config)

    assert cm.delete("theme.mode") is False
    assert cm.config == original


# -------------------------
# validate(): type safety / parseability
# -------------------------

def test_validate_true_for_basic_types(cm):
    cm.config = {"a": 1, "b": True, "c": "x", "d": {"e": 2}}
    assert cm.validate() is True


def test_validate_false_for_unserializable(cm):
    cm.config = {"bad": {1, 2, 3}}
    assert cm.validate() is False


# -------------------------
# Module helpers
# -------------------------

def test_list_modules_finds_enabled_keys(cm):
    cm.config = {
        "modules": {
            "core": {
                "time": {"enabled": True},
                "notes": {"enabled": False},
                "nested": {"thing": {"enabled": True}},
            }
        }
    }
    assert cm.list_modules() == ["core.nested.thing", "core.notes", "core.time"]


def test_list_modules_returns_empty_if_modules_not_dict(cm):
    cm.config = {"modules": "nope"}
    assert cm.list_modules() == []


def test_enabled_modules_returns_only_true(cm):
    cm.config = {
        "modules": {
            "core": {
                "time": {"enabled": True},
                "notes": {"enabled": False},
            }
        }
    }
    assert cm.enabled_modules() == ["core.time"]


def test_enabled_modules_ignores_invalid_enabled_type(cm):
    cm.config = {
        "modules": {
            "core": {
                "time": {"enabled": "yes"},
                "notes": {"enabled": 1},
                "ok": {"enabled": True},
            }
        }
    }
    assert cm.enabled_modules() == ["core.ok"]


# -------------------------
# File I/O regression (tmp_path)
# -------------------------

def test_validate_file_false_for_missing_path(tmp_path):
    cm = ConfigManager.__new__(ConfigManager)
    assert cm.validate_file(tmp_path / "nope.toml") is False


def test_validate_file_false_for_invalid_toml(tmp_path):
    p = tmp_path / "bad.toml"
    p.write_text("this = [not valid\n")
    cm = ConfigManager.__new__(ConfigManager)
    assert cm.validate_file(p) is False


def test_validate_file_true_for_valid_toml(tmp_path):
    p = tmp_path / "ok.toml"
    p.write_text('title = "TermDash"\n[theme]\nmode = "dark"\n')
    cm = ConfigManager.__new__(ConfigManager)
    assert cm.validate_file(p) is True


def test_load_exits_on_parse_error(tmp_path, monkeypatch):
    # Build a manager instance without __init__, but with config_path set.
    cm = ConfigManager.__new__(ConfigManager)
    cm.config_path = tmp_path / "config.toml"
    cm.config_path.write_text("broken = [\n")  # invalid TOML

    with pytest.raises(SystemExit) as e:
        cm.load()

    assert e.value.code == FILE_PARSE_ERROR


def test_save_uses_self_validate_and_rolls_back_on_failure(cm, tmp_path, monkeypatch):
    """
    Regression test: catches the bug `if not validate():` in save().
    Once you fix save() to call self.validate(), this will pass.
    """
    cm.config_path = tmp_path / "config.toml"
    cm.config = {"theme": {"mode": "dark"}}
    cm._bak_config = copy.deepcopy(cm.config)

    # Force validation failure
    monkeypatch.setattr(cm, "validate", lambda: False)

    ok = cm.save()
    assert ok is False
    assert cm.config == cm._bak_config
