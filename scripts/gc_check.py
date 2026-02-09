import gc
from config_parser.config_manager import ConfigManager

def make_cm():
    cm = ConfigManager.__new__(ConfigManager)
    cm.config = {}
    cm._bak_config = {}
    return cm

def main():
    gc.collect()
    before = len(gc.get_objects())

    for _ in range(20000):
        cm = make_cm()
        cm.set("theme.mode", "dark")
        cm.validate()
        # cm goes out of scope each loop

    gc.collect()
    after = len(gc.get_objects())

    print("gc objects before:", before)
    print("gc objects after :", after)
    print("delta:", after - before)

if __name__ == "__main__":
    main()
