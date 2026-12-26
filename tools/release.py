#!/usr/bin/env python3
"""Pack the parts as one SolidCraft parts library: dist/printer-parts-VERSION.zip and its manifest for tangency-labs/solidcraft-parts."""
import hashlib, json, sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R/"dist"; D.mkdir(exist_ok=True); J = json.loads((R/"parts.json").read_text()); V = J["version"]; TOP = "3D Printer Parts"
# The index takes no manufacturer's own CAD. These boards show two Amphenol connector models: they stay in the repository only.
LEFT_OUT = {f"Printrbot parts/Electronics/Printrboard {r}.sc" for r in ("D", "F5", "F6")}
listed = {p["file"]: p["sha256"] for l in J["libraries"].values() for p in l}; z = D/f"printer-parts-{V}.zip"; n = 0
missing = LEFT_OUT-set(listed)
if missing: sys.exit(f"left out, but not there: {missing}")
def put(f, name, data):
    i = zipfile.ZipInfo(f"{TOP}/{name}", (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; f.writestr(i, data)
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    put(f, "README.md", f"# {TOP} {V}\n\nMade by the Printer Museum: https://github.com/printermuseum/printer-parts\n\n- `Printer parts/`: drawn by us from standards, data sheets and our own measuring, CC0-1.0.\n- `Printrbot parts/`: from Printrbot's own published CAD, CC-BY-SA-3.0, credit Printrbot.\n\nThe Printrboards are only in the repository, because two of their connectors are Amphenol's own models.\n")
    for folder in ("Printer parts", "Printrbot parts"):
        for p in sorted((R/folder).rglob("*")):
            rel = p.relative_to(R).as_posix()
            if p.is_symlink(): sys.exit(f"link not allowed: {p}")
            if p.is_dir() or p.name.startswith(".") or rel in LEFT_OUT or p.name == "NOTICE.md": continue
            if p.suffix not in (".sc", ".md") and p.name != "LICENSE": sys.exit(f"not allowed in a library: {rel}")
            if p.suffix == ".sc":
                n += 1
                if listed.get(rel) != hashlib.sha256(p.read_bytes()).hexdigest(): sys.exit(f"parts.json is old for {rel}")
                if b"Amphenol" in b"".join(q for q in map(zipfile.ZipFile(p).read, zipfile.ZipFile(p).namelist())): sys.exit(f"Amphenol model in {rel}")
            put(f, rel, p.read_bytes())
m = {"$schema": "../../schema/library.schema.json", "manifest_version": 1, "id": "printermuseum.printer-parts", "name": TOP, "publisher": "printermuseum", "repo": "printermuseum/printer-parts",
     "release": {"tag": f"v{V}", "asset": z.name, "sha256": hashlib.sha256(z.read_bytes()).hexdigest(), "size": z.stat().st_size}, "format": "folder", "format_version": 1, "min_solidcraft": "0.72.0", "license": "CC0-1.0 AND CC-BY-SA-3.0",
     "description": "The bought parts of 3D printers (\"vitamins\"), with sizes to pick: hot ends, extruders, fans, blowers, probes, plugs, couplers, leadscrews, pulleys and bearings. Our own drawings are CC0; the folder from Printrbot's published CAD is CC BY-SA 3.0.",
     "tags": ["3d-printer", "vitamins", "hotend", "fan", "leadscrew", "connectors"], "homepage": "https://github.com/printermuseum/printer-parts", "tier": "unverified"}
(D/"printer-parts.json").write_text(json.dumps(m, indent=2, ensure_ascii=False)+"\n"); print(z.name, n, "parts", z.stat().st_size, m["release"]["sha256"])
