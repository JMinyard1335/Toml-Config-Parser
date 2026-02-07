# Toml Config Parser
A Toml config manager written for my module based terminal dashboard TermDash. As such if you are looking for a generic config manager look elsewhere or better yet just write one to suit your needs. If your needs happen to be the same as mine neat I hope this piece of code helps you out. This module uses the following imports/packages:

- tomllib: read toml.
- tomli_w: write toml.
- platformdir: for the users config dir across systems.
- pathlib: general path manipulation.
- sys: exit codes
- pytest
- copy
- shutil
- typing


## The Goal
The goal of this piece of software is to load in an apps config file, allow it to be modified and saved back to the config file while making sure there are no parse errors to the updated config file. The API needs to have a clean way to load, add, and modify the config dict that represents the Toml config.

## Sample Config Layout
```toml
[dashboard]
title = "My Dashboard"
subtitle = "whats in store"

[theme]
mode = "dark"
name = "my theme"
font = "VictorMonoNerdFontMono"

[modules.clock]
enabled = true
format = "24hr"

[modules.notes]
enabled = true
save_dir = "$HOME/Documents"

[modules.todo]
enabled = true
save_dir = "$HOME/Documents"

[modules.weather]
enabled = false
locations = ["dallas", "new-york", "dubai"]
provider = "openWeather"
api-key = "12345678fsdf34234"

```

And the above file when loaded into the config manager will be stored in a dict that looks like the following:

```
{
	'dashboard': {
		'title': 'My Dashboard', 
		'subtitle': 'whats in store'
	}, 
	'theme': {
		'mode': 'dark', 
		'name': 'my theme', 
		'font': 'VictorMonoNerdFontMono'
	}, 
	'modules': {
		'clock': {
			'enabled': True, 
			'format': '24hr'
		}, 
		'notes': {
			'enabled': True, 
			'save_dir': '$HOME/Documents'
		}, 
		'todo': {
			'enabled': True, 
			'save_dir': '$HOME/Documents'
		}, 
		'weather': {
			'enabled': False, 
			'locations': ['dallas', 'new-york', 'dubai'], 
			'provider': 'openWeather', 
			'api-key': '12345678fsdf34234'
		}
	}
}
```

## API
This module needs to be able to load in the config file into a local variable that can be read and modified. When the config that was loaded is modified it needs to be written back to the config file. The new config needs to be validated and if there are syntax error it must not replace the old one. There should be a way to add new values to modules and regular tables, There should be a way to modify values of a given module or table. The difference between modify and Add is that if the key does not already exist modify will not add it where add will add the key to the config if it does not already exist. 

```python
def __init__(self, config_file: str, default_config: Path, app_name: str);
def load(self, config_path: Path) -> dict[str, Any];
def save(self, config_path: Path) -> bool;
def add(self, table: str, key: str, value: Any) -> dict[str, Any];
def addModule(self, table: str, key: str, value: Any) -> dict[str, Any];
def modify(self, table: str, key: str, value: Any) -> bool;
def modifyModule(self, table: str, key: str, value: Any) -> bool;
def validateConfig(self) -> bool;
def validateConfigFile(self, config_path: Path) -> bool;
def validateConfigStr(self, config_str: str) -> bool;
def createNewConfig(self, config_path: Path) -> bool;

```
