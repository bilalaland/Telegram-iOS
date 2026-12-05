"""Print '<runtime id> <device type id>': the newest general iOS runtime and an iPhone Pro it supports."""
import json
import re
import subprocess

runtimes = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "runtimes", "-j"]))["runtimes"]
general = [r for r in runtimes if r.get("platform") == "iOS" and r.get("isAvailable")
           and re.search(r"iOS-\d+(-\d+)*$", r["identifier"])]
general.sort(key=lambda r: [int(p) for p in r["version"].split(".")])
runtime = general[-1]
names = {d["name"]: d["identifier"] for d in runtime.get("supportedDeviceTypes", [])}
for wanted in ("iPhone 17 Pro", "iPhone 18 Pro", "iPhone 16 Pro"):
    if wanted in names:
        device = names[wanted]
        break
else:
    pro = sorted(n for n in names if n.startswith("iPhone") and n.endswith(" Pro"))
    device = names[pro[-1]] if pro else names[sorted(n for n in names if n.startswith("iPhone"))[-1]]
print(runtime["identifier"], device)
