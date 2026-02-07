# Feb 06, 2026 <2026-02-06 Fri>
The following methods have been added with test.
- __init__
- load
- save
- createNewConfig
- validateConfigStr
- validateConfigFile

# Feb 07, 2026 <2026-02-07 Sat>
Version 1.0 is out now with the following API and Tests

## API
```python
def __init__(self, config_file: str, default_config: Path, app_name: str)
def load(self, config_path: Path) -> dict[str, Any]
def save(self, config_path: Path) -> bool
def add(self, table: str, key: str, value: Any) -> dict[str, Any]
def addModule(self, table: str, key: str, value: Any) -> dict[str, Any]
def modify(self, table: str, key: str, value: Any) -> bool
def modifyModule(self, table: str, key: str, value: Any) -> bool
def validateConfig(self) -> bool
def validateConfigFile(self, config_path: Path) -> bool
def validateConfigStr(self, config_str: str) -> bool
def createNewConfig(self, config_path: Path) -> bool

```

## Test
To run the tests simply run the command `python3 -m pytest` from the projects root directory.
