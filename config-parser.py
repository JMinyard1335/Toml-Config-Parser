import sys
import tomllib 
import tomli_w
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
        self.config_dir: Path = Path(user_data_dir(app_name)) # place to store real config.

        if not self.data_dir.is_dir():
            # the data dir does not exist make it
            pass

        if not self.config_dir.is_dir():
            # the config dir does not exist make it.
            pass

        # Place the default config into the data dir.
        
        if not self.config_dir.joinpath(config_file).is_file():
            # if the config file is not in the config dir move it here.
            pass
        
        if not self.validateConfig(self._construct_config_path()):
            sys.exit(INVALID_FILE)
            
        self.config = self.load(self._construct_config_path())
        self.bak_config = self.config # holds a backup when changes are made. if changes are not valid use this to revert.

    
    def load(self, config_path: Path) -> dict[str, Any]:
        '''Load the entire config from config_file and stores it in config.
        also creates a list of the active module names.
        
        Return:
                dict[str, Any], representing the config file.
        '''
        cp: Path = config_path
        if not self.validateConfig(cp):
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
        for m in self.config.get("modules"):
            if m.get("enabled") == True:
                self.enabled_modules.append(m)
                
        return self.config

    
    def save(self, config_path: Path) -> bool:
        '''Saves the entire config backinto the config_file.

        Return:
                True, if the config was successfully saved.
        '''
        # load the config into a temp file or string.
        test_str: str = tomli_w.dumps(self.config)
        if not self.validateConfigStr(test_str):
            print(f"[ConfigManager]: Modified config is invalid changes will not be applied.")
            self.config = self.bak_config # Restore the valid config.
            return False

        # if its valid save it.
        try:
            with open(str(config_path), "rb") as f:
                tomli_w.dump(self.config, f)
                return True
        except FileNotFoundError as e:
            print(f"[ConfigManager]: No config file to save to. {e}")
            return False
        

    def modify(self, table: str, key: str, value: Any) -> bool:
        '''Attempts to add the key value pair to the given table
        If the key or table does not exist then the value will not be added.

        Return:
                True, if the value was modified.
        '''
        return False


    def modifyModule(self, table: str, key: str, value: Any) -> bool:
        '''Attempts to modify the given key value for the given module table.
        If the key or table does not exist then the value will not be added.

        Return:
                True, if the value was modified.
        '''
        return False


    def add(self, table: str, key: str, value: Any) -> dict[str, Any]:
        '''Adds the given key value pair to the table if it does not exist,
        modifies the values if it does already exist.

        Return:
                dict[str, Any]: the modified config dict.
        '''
        return {}


    def addModule(self, table: str, key: str, value: Any) -> dict[str, Any]:
        '''Adds the given key value pair to the module table if it does not exist,
        modifies the values if it does already exist.

        Return:
                dict[str, Any]: the modified config dict.
        '''
        return {}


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


    def createNewConfig(self, config_path: Path) -> bool:
        '''Creates a new config file in the users config dir.

        Return:
                   True, if the config file is written correctly.
        '''
        
        return False
        

    def _construct_config_path(self) -> Path:
        '''Constructs the full path to the config file.'''
        return Path(self.config_dir, self.config_file)
