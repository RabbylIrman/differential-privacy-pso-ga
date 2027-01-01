"""Jalankan dari direktori dp-sensitivitas-pso-ga dengan venv aktif.
Baca hasil utama COMPAS k=5; hitung ulang k=4 hanya dalam direktori sementara.
Tidak mengunggah apa pun dan tidak membaca data primer.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import csv, datetime, json, re, shutil, subprocess, sys, zipfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "hasil" / "compas"
def baca(folder):
    info = (folder/"ringkasan.md").read_text(encoding="utf-8-sig")
    def angka(pattern):
        m = re.search(pattern,info)
        if not m:
            raise ValueError("Format ringkasan tidak dikenali: "+pattern)
        return int(m.group(1))
    k = angka(r"k dipakai:\s*(\d+)")
    size = [angka("rho_"+p+r"=(\d+)") for p in "lmh"]
    if [angka(n+r":\s*(\d+)") for n in ("Record valid","Run","populasi","iterasi","seed")] != [7214,30,20,50,1] or sum(size)!=7214:
        raise ValueError("Periksa N, jumlah run, populasi, iterasi dan seed COMPAS.")
    def rows(name):
        with (folder/name).open(encoding="utf-8-sig",newline="") as f:
            return list(csv.DictReader(f))
    eps={i["Optimizer"]:float(i["eps*"]) for i in rows("optimasi.csv") if i["Partisi"]=="rho_m"}
    met={i["Metode"]:[float(i[t]) for t in ["QErate","DRC","CErate","SADR","AA"]] for i in rows("metrik.csv") if i["Metode"] in ("PSO-DP","GA-DP")}
    return k,size,{o:[eps[o]]+met[o+"-DP"] for o in ["PSO","GA"]}

def banding(a,b):
    if (a[0],b[0])!=(5,4):
        raise ValueError("Ablasi tidak sah: diperlukan k=5 dan k=4, cek k dipakai.")
    def fmt(x):
        return f"{x:.5f}".replace(".",",")
    report=["Pada $k=4$, ukuran partisi rendah, sedang, dan tinggi menjadi "+", ".join(str(n) for n in b[1])+" dibandingkan "+", ".join(str(n) for n in a[1])+" pada $k=5$."]
    changes=[]
    for o in ("PSO","GA"):
        changes.append(o+" ("+"; ".join(fmt(a[2][o][i])+r"$\to$"+fmt(b[2][o][i]) for i in range(3))+")")
    report.append(r"Perubahan $\eps_{\rho_m}$, QE dan DRC dari $k=5$ ke $k=4$, secara berurutan, ialah "+" dan ".join(changes)+".")
    return "\n".join(report)+"\n"

def main():
    a=baca(BASE)
    conf=json.loads((ROOT/"configs/compas.json").read_text(encoding="utf-8-sig"))
    if conf.get("name")!="compas" or Path(conf["csv"])!=Path("data/compas.csv") or a[0]!=5:
        sys.exit("Gunakan konfigurasi COMPAS standar dan hasil utama k=5.")
    with TemporaryDirectory(prefix="studi_compas_") as tmp:
        work=Path(tmp)
        for file in ("dpkustom.py","configs/compas.json","data/compas.csv"):
            (work/file).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/file,work/file)
        command=["dpkustom.py","--config","configs/compas.json","--runs","30","--seed","1","--k","4"]
        subprocess.run([sys.executable,*command],cwd=work,check=True)
        alt=work/"hasil/compas"
        b=baca(alt)
        tex=banding(a,b)
        dest=ROOT/("ablasi_compas_"+datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
        dest.mkdir()
        shutil.copytree(alt,dest/"hasil_k4")
        (dest/"ablasi.tex").write_text(tex,encoding="utf-8")
        with (dest/"perbandingan.csv").open("w",encoding="utf-8",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(["k","rho_l","rho_m","rho_h","algoritma","eps_m","QE","DRC","CE","SADR","AA"])
            for k,ns,opts in (a,b):
                for opt,vals in opts.items():
                    writer.writerow([k,*ns,opt,*vals])
        target=dest/"pelengkap_ablasi.zip"
        with zipfile.ZipFile(target,"x",zipfile.ZIP_DEFLATED) as z:
            for x in ("ablasi.tex","perbandingan.csv"):
                z.write(dest/x,x)
            z.writestr("perintah.txt","python "+" ".join(command)+"\n")
            for x in ("README.md","dpkustom.py","dpkustom_latex.py","configs/compas.json","configs/bank.json","configs/adult.json","configs/primer_logout.json"):
                if (ROOT/x).is_file():z.write(ROOT/x,x)
            for name in ["optimasi.csv","optimasi_semua_run.csv","metrik.csv","ringkasan.md","elbow.png","konvergensi.png"]:
                z.write(alt/name,"compas_k4/"+name)
        print(tex)
        print("Bandingkan perbandingan.csv dan salin ablasi.tex ke proyek laporan.")
        print("Periksa isi ZIP sebelum dibagikan:",target)
if __name__=="__main__":
    main()
