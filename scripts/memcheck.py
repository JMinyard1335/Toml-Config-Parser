import tracemalloc
from config_parser import ConfigManager

def make_cm():
    cm = ConfigManager.__new__(ConfigManager)
    cm.config = {"modules": {"core": {"time": {"enabled": True}}}}
    cm._bak_config = {}
    return cm

def workload(cm, n=50_000):
    for _ in range(n):
        cm.set("theme.mode", "dark")
        cm.get("theme.mode")
        cm.update("theme.mode", "light")
        cm.list_modules()
        cm.enabled_modules()

def main():
    cm = make_cm()

    import tracemalloc
    tracemalloc.start()

    snap0 = tracemalloc.take_snapshot()
    workload(cm, 50_000)
    snap1 = tracemalloc.take_snapshot()
    workload(cm, 50_000)
    snap2 = tracemalloc.take_snapshot()

    print("First run growth:")
    for s in snap1.compare_to(snap0, "lineno")[:10]:
        print(s)

    print("\nSecond run growth:")
    for s in snap2.compare_to(snap1, "lineno")[:10]:
        print(s)



if __name__ == "__main__":
    main()
