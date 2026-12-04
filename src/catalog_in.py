"""The catalog as published from the operations sheet.

When catalog.json sits next to this file, it replaces the lists in data.py: same service and bundle IDs, with the
names, prices, wording and "you bring" lists from the Google Sheet. Without the file the page is built from data.py.
The file is written by the bot on the Pi (pi/jobs/ibssite.sh publish in the pi-bridge repository).
"""
import json
import pathlib

FILE = pathlib.Path(__file__).resolve().parent / "catalog.json"


def apply(g):
    """Overwrite ONE_TIME, MONTHLY, BUNDLES, TURNKEY and AS_OF in data.py's namespace `g`, and add BRING_BY_KEY."""
    if not FILE.exists():
        return False
    cat = json.loads(FILE.read_text(encoding="utf-8"))
    area_id = {name: aid for aid, name, _ in g["AREAS"]}
    svc, bun = cat["services"], cat["bundles"]
    one = [(int(k), area_id[s["area"]], s["name"], s["lo"], s["hi"], "" if s.get("unit") == "a month" else s.get("unit", ""),
            s.get("problem", ""), s["deliver"]) for k, s in svc.items() if not s["monthly"]]
    mon = [(int(k[1:]), area_id[s["area"]], s["name"], s["lo"], s["hi"], s.get("problem", ""), s["deliver"], list(s.get("builds", [])))
           for k, s in svc.items() if s["monthly"]]
    g["ONE_TIME"] = sorted(one, key=lambda r: r[0])
    g["MONTHLY"] = sorted(mon, key=lambda r: r[0])
    g["BUNDLES"] = sorted(((int(k[1:]), b["name"], b["lo"], b["hi"], b["slo"], b["shi"], b["monthly"], list(b["parts"]), b["pitch"])
                           for k, b in bun.items() if b["parts"]), key=lambda r: r[0])
    whole = next((k, b) for k, b in bun.items() if not b["parts"])
    g["TURNKEY"] = {"id": int(whole[0][1:]), "name": whole[1]["name"], "low": whole[1]["lo"], "high": whole[1]["hi"],
                    "sep_low": whole[1]["slo"], "sep_high": whole[1]["shi"], "pitch": whole[1]["pitch"]}
    g["AS_OF"] = cat.get("as_of") or g["AS_OF"]
    g["BRING_BY_KEY"] = {k: list(s.get("bring", [])) for k, s in svc.items()}
    public = {k: e["status"] for k, e in {**svc, **bun}.items() if e.get("status") in ("in_development", "pilot")}
    if any("status" in e for e in {**svc, **bun}.values()):      # a catalog published before statuses keeps data.py's
        g["STATUS"] = public
    return True
