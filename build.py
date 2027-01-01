"""Собирает папку public: сам сайт, моды, архив и список mods.json."""
import hashlib, json, shutil, zipfile
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).parent
out = root / "public"
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(root / "site", out)
(out / "mods").mkdir()

mods = []
with zipfile.ZipFile(out / "modpack.zip", "w", zipfile.ZIP_STORED) as z:
    for f in sorted((root / "mods").glob("*.jar"), key=lambda p: p.name.lower()):
        data = f.read_bytes()
        shutil.copy(f, out / "mods" / f.name)
        z.write(f, f.name)
        mods.append({"name": f.name, "size": len(data), "hash": hashlib.sha256(data).hexdigest()})

version = hashlib.sha256("".join(m["name"] + m["hash"] for m in mods).encode()).hexdigest()[:12]
info = {"version": version, "updated": datetime.now(timezone.utc).isoformat(), "mods": mods}
(out / "mods.json").write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
print(f"Модов: {len(mods)}, версия {version}")
