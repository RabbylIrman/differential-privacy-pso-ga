"""Simpan di samping dpkustom_latex.py; jalankan python cek_elbow.py.
Hanya membaca data sekunder Bank dan Adult; hasil utama dipertahankan.
"""
from datetime import datetime
from pathlib import Path
import json
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
TARGET = {"bank": (3, 45211), "adult": (5, 30718)}

def main():
    configs = {}
    for name in TARGET:
        cfg = json.loads((ROOT / "configs" / (name + ".json")).read_text(encoding="utf-8-sig"))
        data = ROOT / "data" / (name + ".csv")
        if cfg.get("name") != name or not data.is_file():
            raise SystemExit(f"Periksa configs/{name}.json dan data/{name}.csv.")
        # k=None meminta program menggunakan hasil siku yang dihitung sendiri.
        cfg.update(k=None, csv=f"data/{name}.csv", runs=30, seed=1, pop=20, iters=50)
        configs[name] = cfg
    out = ROOT / ("uji_elbow_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    out.mkdir()
    print("Folder terpisah:", out, flush=True)
    log = []
    for name, cfg in configs.items():
        cfg["out_dir"] = out.name
        fn = out / (name + ".json")
        fn.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        cmd = ["dpkustom_latex.py", "--config", fn.relative_to(ROOT).as_posix()]
        subprocess.run([sys.executable, *cmd], cwd=ROOT, check=True)
        log.append("python " + " ".join(cmd))
        text = (out / name / "ringkasan.md").read_text(encoding="utf-8-sig")
        k, n = TARGET[name]
        ok = (f"k (siku elbow): {k}; k dipakai: {k};" in text and
              f"Record valid: {n};" in text)
        log.append(name + (": N dan k sesuai laporan." if ok else ": periksa perbedaan N atau k dengan Tabel IV."))
    dest = out / "pembanding_elbow.zip"
    with ZipFile(dest, "x", compression=ZIP_DEFLATED) as z:
        z.writestr("pemeriksaan.txt", "\n".join(log)+"\n")
        z.write(Path(__file__), "cek_elbow.py")
        for name in TARGET:
            z.write(out / (name + ".json"), name + ".json")
            for fname in ("metrik.csv", "optimasi.csv", "optimasi_semua_run.csv",
                          "ringkasan.md", "gambar_elbow.tex", "gambar_konvergensi.tex"):
                z.write(out / name / fname, name + "/" + fname)
    print("\n".join(log))
    print("Selesai. ZIP ringkasan:", dest)

if __name__ == "__main__":
    main()
