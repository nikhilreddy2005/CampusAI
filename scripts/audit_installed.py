"""Audit installed Python packages, retaining an explicit upstream-version mapping.

A vendor CPU wheel may have a PEP 440 local suffix absent from PyPI.
Audit the corresponding public release, not a silently omitted package.
This cannot certify vendor-specific binary contents or native libraries.
"""
import json
from importlib.metadata import distributions
from pathlib import Path
import subprocess
import sys
from packaging.utils import canonicalize_name
from packaging.version import Version

def audit_inventory(packages):
    inventory=[]
    seen=set()
    for name,raw in packages:
        name=canonicalize_name(name)
        if name in seen:
            raise ValueError(f"Duplicate installed distribution: {name}")
        seen.add(name)
        version=Version(raw)
        # Restrict the known mapping to the official Torch CPU build.
        if version.local and not (name=="torch" and version.local=="cpu"):
            raise ValueError(f"Unsupported local version: {name} {raw}")
        inventory.append({"name":name,"installed":raw,"audit_version":version.public if version.local else raw})
    return sorted(inventory,key=lambda x:x["name"])

def main():
    inventory=audit_inventory((d.metadata["Name"],d.version) for d in distributions())
    out=Path(".local")
    out.mkdir(exist_ok=True)
    (out/"audit-inventory.json").write_text(json.dumps(inventory,indent=2),encoding="utf-8")
    pins=out/"audit-requirements.txt"
    pins.write_text("".join(f"{x['name']}=={x['audit_version']}\n" for x in inventory),encoding="utf-8")
    print(json.dumps({"distribution_count":len(inventory),"upstream_mappings":[x for x in inventory if x["installed"]!=x["audit_version"]]},indent=2),flush=True)
    # Every distribution is pinned, including transitive dependencies. No dependency
    # resolution and no ignored vulnerability IDs. A strict lookup failure is fatal.
    subprocess.run([sys.executable,"-m","pip_audit","--strict","--no-deps","--disable-pip","--progress-spinner","off","-r",str(pins)],check=True)
if __name__=="__main__":
    main()
