import sys
import shutil
import copy
import tomllib
import tomli_w

from pathlib import Path
from typing import Any, Optional
from platformdirs import user_config_dir, user_data_dir


INVALID_FILE = 1
FILE_NOT_FOUND = 2
FILE_PARSE_ERROR = 3


class ConfigManager:
    """
    TermDash TOML Config Manager

    This manager loads and edits a TOML config file using dot-paths.

    Examples:
        cm.get("theme.mode")
        cm.set("theme.mode", "dark")
        cm.set("modules.core.time.enabled", True)
        cm.update("dashboard.title", "My Dashboard")
        cm.delete("modules.core.time")

    Module Convention:
        modules.<plugin_id>.enabled = true/false
    """


    ## -----------------------------------------------------------------------------------
    ##                                                   Initalize
    ## -----------------------------------------------------------------------------------
    def __init__(self, config_file: str, default_config: Path, app_name: str):
        # Assign default variable values
        self.app_name = app_name
        self.config_file = config_file
        self.default_config = default_config

        # Define the config and data paths.
        self.data_dir: Path = Path(user_data_dir(app_name))
        self.config_dir: Path = Path(user_config_dir(app_name))

        # Make sure the config and data dirs exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)

        # Make sure the defaut config is found.
        if not default_config.is_file():
            raise FileNotFoundError(f"Default config not found: {default_config}")

        # Store a copy of the default config in the app data dir
        # on linux ~/.local/share/termdash/
        default_copy_path = self.data_dir / default_config.name
        if not default_copy_path.is_file():
            shutil.copy2(default_config, default_copy_path)

        # Ensure the real config exists
        self.config_path = self.config_dir / config_file
        if not self.config_path.is_file(): # if there is no main config copy the default config to the config dir.
            shutil.copy2(default_config, self.config_path)
            pass

        # make sure the config is valid.
        if not self.validate_file(self.config_path):
            sys.exit(INVALID_FILE)
            pass

        # load the config and make the initial backup.
        self.config: dict[str, Any] = self.load()
        self._bak_config: dict[str, Any] = copy.deepcopy(self.config)


## ---------------------------------------------------------------------------------------
##                                                FILE IO
## ---------------------------------------------------------------------------------------
    def load(self) -> dict[str, Any]:
        """Loads config from disk into memory."""
        try: # attempt to open the config file.
            with open(self.config_path, "rb") as f:
                self.config = tomllib.load(f)

        except FileNotFoundError: # if the file is not found resotre the default config.
            print(f"[ConfigManager]: Config file missing: {self.config_path}")
            if not self.restore_default():
                sys.exit(FILE_NOT_FOUND)
                pass
            
            print(f"[ConfigManager]: A new config was written at {self.config_path}.")
            with open(self.config_path, "rb") as f:
                self.config = tomllib.load(f)
                pass

        except tomllib.TOMLDecodeError as e:
            print(f"[ConfigManager]: TOML parse error: {e}")
            sys.exit(FILE_PARSE_ERROR)

        return self.config

    
    def save(self) -> bool:
        """Writes config to disk (validates first)."""
        # Make a copy before saving.
        self._bak_config = copy.deepcopy(self.config)

        # Make sure the config is valid before writing it.
        if not self.validate(): # returns false on any exception.
            self.config = self._bak_config
            return False

        try: # If the config was valid save it.
            with open(self.config_path, "wb") as f:
                tomli_w.dump(self.config, f)
            return True

        except OSError as e: # Make sure it saves other wise roll back.
            print(f"[ConfigManager]: Failed to write config file: {e}")
            self.config = self._bak_config # If something goes wrong restore the backup
            return False

        
    def restore_default(self) -> bool:
        """Restores config.toml from the default copy in data_dir."""
        try: # Check to see if the default config exists.
            default_copy_path = self.data_dir / self.default_config.name
            if not default_copy_path.is_file():
                print(f"[ConfigManager]: No default config found at {default_copy_path}")
                return False

            self.config_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure the config path exists.
            shutil.copy2(default_copy_path, self.config_path) # Copy the default config to the config dir
            return True
        
        except OSError:   # Check for any errors after copying.
            return False

    # -------------------------
    # Validation
    # -------------------------

    def validate(self) -> bool:
        """Validate current config dict is TOML serializable + parseable."""
        try:
            s = tomli_w.dumps(self.config)
            tomllib.loads(s)
            return True
        except Exception:
            return False

        
    def validate_file(self, path: Path) -> bool:
        """Validate file exists and is valid TOML."""
        try:
            with open(path, "rb") as f:
                tomllib.load(f)
            return True
        except (FileNotFoundError, tomllib.TOMLDecodeError):
            return False

    # ------------------------------------------------------------------------------------
    #                                           Dot Path Helpers
    # ------------------------------------------------------------------------------------

    def _walk(self, path: str) -> Any | None:
        """
        Walk a dot-path and return the value, or None if missing.
        """
        node: Any = self.config

        for part in path.split("."):
            if not isinstance(node, dict):
                return None
            node = node.get(part)
            if node is None:
                return None

        return node

    
    def _ensure_parent(self, path: str) -> tuple[dict[str, Any] | None, str | None]:
        """
        Ensure parent dict exists for a given dot-path.

        Returns:
            (parent_dict, final_key)
        """
        if "." not in path:
            return None, None

        parts = path.split(".")
        parent_path = ".".join(parts[:-1])
        key = parts[-1]

        node: Any = self.config

        for part in parent_path.split("."):
            if not isinstance(node, dict):
                return None, None

            if part not in node:
                node[part] = {}

            node = node[part]

            if not isinstance(node, dict):
                return None, None

        return node, key

    # ------------------------------------------------------------------------------------
    #                                                 Public API 
    # ------------------------------------------------------------------------------------

    def get(self, path: str, default: Any = None) -> Any:
        """
        Get a value from config.

        Example:
            cm.get("theme.mode")
        """
        value = self._walk(path) # pulls the value out of the dot.path.
        return default if value is None else value

    
    def exists(self, path: str) -> bool:
        """Return True if a dot-path exists."""
        return self._walk(path) is not None

    
    def set(self, path: str, value: Any) -> bool:
        """
        Set a value at a dot-path.
        Creates missing tables automatically.

        Example:
            cm.set("modules.core.time.enabled", True)
        """
        parent, key = self._ensure_parent(path)
        if parent is None or key is None:
            return False

        self._bak_config = copy.deepcopy(self.config)

        parent[key] = value

        if not self.validate():
            self.config = self._bak_config
            return False

        return True

    
    def update(self, path: str, value: Any) -> bool:
        """
        Update a value ONLY if the key already exists.
        Does not create missing paths.
        """
        if "." not in path:
            return False

        parts = path.split(".")
        parent_path = ".".join(parts[:-1])
        key = parts[-1]

        parent = self._walk(parent_path)

        if not isinstance(parent, dict):
            return False

        if key not in parent:
            return False

        self._bak_config = copy.deepcopy(self.config)

        parent[key] = value

        if not self.validate():
            self.config = self._bak_config
            return False

        return True

    
    def delete(self, path: str) -> bool:
        """
        Delete a key at a dot-path.
        """
        if "." not in path:
            return False

        parts = path.split(".")
        parent_path = ".".join(parts[:-1])
        key = parts[-1]

        parent = self._walk(parent_path)

        if not isinstance(parent, dict):
            return False

        if key not in parent:
            return False

        self._bak_config = copy.deepcopy(self.config)

        del parent[key]

        if not self.validate():
            self.config = self._bak_config
            return False

        return True

    # ------------------------------------------------------------------------------------
    #                                             Module Helpers
    # ------------------------------------------------------------------------------------

    def list_modules(self) -> list[str]:
        """
        Returns module IDs found under [modules.*] that have an 'enabled' key.

        Returns:
            ["core.time", "com.user.todo", ...]
        """
        modules = self.config.get("modules")

        if not isinstance(modules, dict):
            return []

        found: list[str] = []

        def walk(prefix: str, node: dict[str, Any]) -> None:
            for key, value in node.items():
                if not isinstance(key, str):
                    continue
                if not isinstance(value, dict):
                    continue

                module_id = f"{prefix}.{key}" if prefix else key

                if "enabled" in value:
                    found.append(module_id)
                else:
                    walk(module_id, value)

        walk("", modules)
        return sorted(found)

    
    def enabled_modules(self) -> list[str]:
        """Returns module IDs that have enabled = True."""
        enabled: list[str] = []

        for module_id in self.list_modules():
            val = self.get(f"modules.{module_id}.enabled", False)

            if val is True:
                enabled.append(module_id)

            elif val is not False:
                print(
                    f"[ConfigManager]: Warning - module '{module_id}' has invalid "
                    f"'enabled' value (must be bool): {val!r}"
                )

        return enabled
