#!/usr/bin/env python3
"""Dograh UI upload kaam na kare to yeh script API se agent bana deti hai aur asli error dikhati hai.

Use:
  export DOGRAH_URL=https://<aapka-dograh-api>     # jaise https://dograh.example.com  (backend, port 8000 wala)
  export DOGRAH_API_KEY=dg_xxx                     # Dograh > Developers > API Keys
  python3 scripts/upload_to_dograh.py              # dono agents
  python3 scripts/upload_to_dograh.py dograh/sure60_incoming_agent.json
"""
import json, os, sys, pathlib, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
base = os.environ.get("DOGRAH_URL", "").rstrip("/")
key = os.environ.get("DOGRAH_API_KEY", "")
if not base or not key:
    sys.exit("DOGRAH_URL aur DOGRAH_API_KEY set karein (README dekhein).")

files = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((ROOT / "dograh").glob("sure60_*_agent.json"))
for f in files:
    data = json.loads(f.read_text(encoding="utf-8"))
    body = json.dumps({"name": data["name"], "workflow_definition": data["workflow_definition"]}).encode()
    req = urllib.request.Request(f"{base}/api/v1/workflow/create/definition", data=body, method="POST",
                                 headers={"Content-Type": "application/json", "X-API-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.loads(r.read())
            print(f"OK  {f.name}: agent id={res.get('id')}  uuid={res.get('workflow_uuid')}  -> {base.replace(':8000','')}/workflow/{res.get('id')}")
    except urllib.error.HTTPError as e:
        print(f"FAIL {f.name}: HTTP {e.code}\n{e.read().decode()[:2000]}")
    except Exception as e:
        print(f"FAIL {f.name}: {e}")
