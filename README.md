# Toml Config Parser
A Toml config manager written for my module based terminal dashboard TermDash. As such if you are looking for a generic config manager look elsewhere or better yet just write one to suit your needs. If your needs happen to be the same as mine neat I hope this piece of code helps you out. This module will use the following packages.

- tomllib: read toml.
- tomli_w: write toml.
- platformdir: for the users config dir across systems.
- pathlib: general path manipulation.
- sys: exit codes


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

- Load: Loads the whole config.
- Save: Saves the whole config.
- Add: Adds a value under the given table
- AddToModule: Adds a value to the given table (table must be a module)
- Modify: Modify a Value of a given table.
- ModifyModule: Modify a value of the given modules table.
- Get: Gets the value associated with a given key.
- GetModule: Gets the value associated with the given key from the given module.
- ValidateConfig: Checks if the config file exists and is valid toml.
