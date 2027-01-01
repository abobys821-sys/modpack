"""Собирает папку public: сам сайт, моды, архив и список mods.json."""
import hashlib, json, shutil, zipfile
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).parent
out = root / "public"
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(root / "site", out)
(out / "mods").mkdir()

# архивы из последнего релиза (папка packs): берём из них только .jar
(root / "mods").mkdir(exist_ok=True)
for pack in sorted((root / "packs").glob("*.zip")):
    with zipfile.ZipFile(pack) as z:
        for item in z.infolist():
            name = item.filename.replace("\\", "/").rsplit("/", 1)[-1]
            if item.is_dir() or not name.endswith(".jar") or name.startswith("._"):
                continue
            with z.open(item) as src, open(root / "mods" / name, "wb") as dst:
                shutil.copyfileobj(src, dst)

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
