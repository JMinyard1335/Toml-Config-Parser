import sys
import tomllib 
import tomli_w
import shutil
import copy
from pathlib import Path
from platformdirs import user_config_dir, user_data_dir
from typing import Any

INVALID_FILE = 1
FILE_NOT_FOUND = 2
FILE_PARSE_ERROR = 3


class ConfigManager:
    '''Manages a module based toml config file located in the users config dir.'''
    
    def __init__(self, config_file: str, default_config: Path, app_name: str):
        '''Create the class and load the config file.'''
        self.app_name: str = app_name
        self.config_file: str = config_file
        self.default_config: Path = default_config
        self.enabled_modules = []
                
        # Set up the user config file and the data folder.
        self.data_dir: Path = Path(user_data_dir(app_name)) # place to store default config.
        self.config_dir: Path = Path(user_config_dir(app_name)) # place to store real config.

        # Make sure the config and data dir exist.
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Make sure the default config exists.
        if not self.default_config.is_file():
            raise FileNotFoundError(f"Default config not found: {self.default_config}")

        # copy default config into the apps data dir.
        default_copy_path = self.data_dir / self.default_config.name
        if not default_copy_path.is_file():
            shutil.copy2(self.default_config, default_copy_path)
            pass

        # ensure the main config exists.
        config_path = self._construct_config_path()
        if not config_path.is_file():
            shutil.copy2(self.default_config, config_path)

        # Validate the config file.
        if not self.validateConfigFile(self._construct_config_path()):
            sys.exit(INVALID_FILE)
            
        self.config = self.load(config_path)
        self.bak_config = copy.deepcopy(self.config) 

        
    def load(self, config_path: Path) -> dict[str, Any]:
        '''Load the entire config from config_file and stores it in config.
        also creates a list of the active module names.
        
        Return:
                dict[str, Any], representing the config file.
        '''
        cp: Path = config_path
        if not self.validateConfigFile(cp):
            sys.exit(INVALID_FILE) # Validate the config

        try: # Attempt to open the config and load it.
            with open(cp, "rb") as f:
                self.config = tomllib.load(f)
                
        except FileNotFoundError as e: # If the file is not found make a new one.
            print(f"[ConfigManager]: Error - File not found {e}")
            print(f"[ConfigManager]: Creating a new config file at - {cp}")
            if not self.createNewConfig(cp): # Create the new config.
                print(f"[ConfigManager]: Error - failed to create the new config file program will exit")
                sys.exit(FILE_NOT_FOUND)
            with open(cp, "rb") as f:
                self.config = tomllib.load(f) # Load in the newly created config.
            
        except tomllib.TOMLDecodeError as e: # if the file could not be parsed crash.
            print(f"[ConfigManager]: Error - File parse error {e}")
            print(f"[ConfigManager]: Failed to parse config at {cp} Please check the file and restart")
            self.config = {}
            sys.exit(FILE_PARSE_ERROR)

        # TODO: FIGURE OUT HOW TO AVOID MAGIC STRINGS!!!!!!!
        modules = self.config.get("modules", {})
        for name, module_cfg in modules.items():
            if module_cfg.get("enabled") is True:
                self.enabled_modules.append(name)
               
        return self.config

    
    def save(self, config_path: Path) -> bool:
        """Saves the entire config back into the config_file.
        
        Return:
        True if the config was successfully saved.
        """
        try:
            test_str: str = tomli_w.dumps(self.config)
        except TypeError as e:
            print(f"[ConfigManager]: Config is not TOML serializable: {e}")
            self.config = self.bak_config
            return False
        
        if not self.validateConfigStr(test_str):
            print("[ConfigManager]: Modified config is invalid changes will not be applied.")
            self.config = self.bak_config
            return False
        
        try:
            with open(config_path, "wb") as f:
                tomli_w.dump(self.config, f)
                return True
        except OSError as e:
            print(f"[ConfigManager]: Failed to save config: {e}")
            return False
        pass
        
    def modify(self, table: str, key: str, value: Any) -> bool:
        """Modify an existing key in an existing top-level table.
            Does NOT create missing tables/keys.
            """
        if table not in self.config:
            return False
        
        if not isinstance(self.config[table], dict):
            return False
        
        if key not in self.config[table]:
            return False
        
        # backup before change
        self.bak_config = copy.deepcopy(self.config)
        
        # apply change
        self.config[table][key] = value
        
        # validate rollback if bad
        if not self.validateConfig():
            self.config = self.bak_config
            return False
        
        return True
    
    

    def modifyModule(self, table: str, key: str, value: Any) -> bool:
        """Modify an existing key in an existing module table.
            Does NOT create missing module tables/keys.
            """
        if "modules" not in self.config:
            return False
        
        if not isinstance(self.config["modules"], dict):
            return False
        
        if table not in self.config["modules"]:
            return False
        
        if not isinstance(self.config["modules"][table], dict):
            return False
        
        if key not in self.config["modules"][table]:
            return False
        
        # backup before change
        self.bak_config = copy.deepcopy(self.config)
        
        # apply change
        self.config["modules"][table][key] = value
        
        # validate rollback if bad
        if not self.validateConfig():
            self.config = self.bak_config
            return False
        
        return True
        
        
    def add(self, table: str, key: str, value: Any) -> dict[str, Any]:
        '''Adds the given key value pair to the table if it does not exist,
        modifies the values if it does already exist.

        Return:
                dict[str, Any]: the modified config dict.
        '''
        # make sure the config is backed up.
        self.bak_config = copy.deepcopy(self.config)

        # Add the new keys value to the config.
        if table not in self.config:
            self.config[table] = {}
            pass

        # make sure the table is made correctly or roll back
        if not isinstance(self.config[table], dict):
            self.config = self.bak_config
            return self.config

        # Set the new table value.
        self.config[table][key] = value

        # If new config is not valid roll back
        if not self.validateConfig():
            self.config = self.bak_config
        return self.config


    def addModule(self, table: str, key: str, value: Any) -> dict[str, Any]:
        '''Adds the given key value pair to the module table if it does not exist,
        modifies the values if it does already exist.

        Return:
                dict[str, Any]: the modified config dict.
        '''
        # Make sure config is backed up
        self.bak_config = copy.deepcopy(self.config)
        
        # Make sure the module exists.
        if "modules" not in self.config:
            self.config["modules"] = {}
            pass
        if not isinstance(self.config["modules"], dict):
            self.config = self.bak_config
            return self.config

        # Make sure the module table exist
        if table not in self.config["modules"]:
            self.config["modules"][table] = {}
            pass
        if not isinstance(self.config["modules"][table], dict):
            self.config = self.bak_config
            return self.config

        # add the key value
        self.config["modules"][table][key] = value

        # validate the config
        if not self.validateConfig():
            self.config = self.bak_config
        
        return self.config


    def validateConfig(self) -> bool:
        '''Looks at the config dict and checks if it is valid.'''
        try:
            ts: str = tomli_w.dumps(self.config)
            tomllib.loads(ts)
            return True
        except (tomllib.TOMLDecodeError, TypeError) as e:
            return False
        

    
    def validateConfigFile(self, config_path: Path) -> bool:
        '''Checks to see if the config file exists and if it is a valid toml file.

        Return:
                True, if the config file is valid.
        '''
        try:
            with open(str(config_path), "rb") as f:
                tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            return False
        except FileNotFoundError as e:
            return False
        return True


    def validateConfigStr(self, config: str) -> bool:
        '''Used to validate if a toml string is a valid toml string.'''
        try:
            tomllib.loads(config)
            return True
        except tomllib.TOMLDecodeError as e:
            return False
        pass

    
    def createNewConfig(self, config_path: Path) -> bool:
        """Copies the default config from the data dir into the config dir.
            
            Return:
            True if the config file was successfully created.
            """
        try:
            default_copy_path = self.data_dir / self.default_config.name
            
            # Make sure the default exists in the data dir
            if not default_copy_path.is_file():
                return False
            
            # Ensure config directory exists
            config_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(default_copy_path, config_path)
            return True
        
        except OSError:
            return False
        
        
    def _construct_config_path(self) -> Path:
        '''Constructs the full path to the config file.'''
        return Path(self.config_dir, self.config_file)
