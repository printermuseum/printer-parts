#!/usr/bin/env python3
"""Pack each library folder as a SolidCraft parts library: dist/NAME-VERSION.zip and its manifest for tangency-labs/solidcraft-parts."""
import hashlib, json, sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R/"dist"; D.mkdir(exist_ok=True); V = json.loads((R/"parts.json").read_text())["version"]
LIB = {"Printer parts": ("printer-parts", "CC0-1.0", "Fans, blowers, shaft couplers, leadscrews, probes, switches, plugs and feet of 3D printers, with sizes to pick. Drawn from standards, data sheets and measuring."),
       "Printrbot parts": ("printrbot-parts", "CC-BY-SA-3.0", "Ubis hot ends, extruders, Printrboards, plugs, pulleys and Z drives of the Printrbot printers, from Printrbot's own published CAD and board files. Two connectors on the boards are Amphenol's own models, see the NOTICE.")}
listed = {p["file"]: p["sha256"] for l in json.loads((R/"parts.json").read_text())["libraries"].values() for p in l}
for folder, (name, lic, text) in LIB.items():
    z = D/f"{name}-{V}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for p in sorted((R/folder).rglob("*")):
            if p.is_symlink(): sys.exit(f"link not allowed: {p}")
            if p.is_dir() or p.name.startswith("."): continue
            rel = p.relative_to(R).as_posix()
            if p.suffix not in (".sc", ".md") and p.name != "LICENSE": sys.exit(f"not allowed in a library: {rel}")
            if p.suffix == ".sc" and listed.get(rel) != hashlib.sha256(p.read_bytes()).hexdigest(): sys.exit(f"parts.json is old for {rel}")
            i = zipfile.ZipInfo(rel, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; f.writestr(i, p.read_bytes())
    m = {"$schema": "../../schema/library.schema.json", "manifest_version": 1, "id": f"printermuseum.{name}", "name": folder, "publisher": "printermuseum", "repo": "printermuseum/printer-parts",
         "release": {"tag": f"v{V}", "asset": z.name, "sha256": hashlib.sha256(z.read_bytes()).hexdigest(), "size": z.stat().st_size}, "format": "folder", "format_version": 1, "min_solidcraft": "0.72.0",
         "license": lic, "description": text, "tags": ["3d-printer"], "homepage": "https://github.com/printermuseum/printer-parts", "tier": "unverified"}
    (D/f"{name}.json").write_text(json.dumps(m, indent=2)+"\n"); print(z.name, z.stat().st_size, m["release"]["sha256"])
