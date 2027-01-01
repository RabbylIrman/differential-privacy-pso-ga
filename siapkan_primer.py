"""Jalankan dari folder utama program dosen: python siapkan_primer.py"""
from pathlib import Path
import csv, json, re, sys, statistics
from collections import Counter
from datetime import datetime

def stop(msg):
    sys.exit(msg)

def main():
    root = Path(__file__).resolve().parent
    source = root/'data'/'respons.csv'
    if not source.exists():
        stop('Simpan salinan ekspor Google Forms sebagai data/respons.csv dalam folder proyek.')
    with source.open(encoding='utf-8-sig',newline='') as f:
        header,*rows=csv.reader(f)
    labels=['timestamp','setelah membaca','berapa usia','rata-rata berapa jam','berapa jumlah akun','apa gender','apa jenjang pendidikan','apa pekerjaan','apakah anda pernah lupa keluar']
    if len(header)!=9 or not all(s.strip().lower().startswith(k) for s,k in zip(header,labels)):
        stop('Susunan kolom berbeda dari ekspor awal. Gunakan CSV dari lembar respons yang sama.')
    print('Nomor baris mengikuti spreadsheet asli: judul di baris 1. Periksa waktu dan jawaban pada ekspor pribadi.')
    print('Jumlah isian:', len(rows))
    print('Keluarkan SEMUA isian uji, sintetis, isian ganda yang diketahui, dan yang tidak dapat dipastikan asalnya.')
    raw=input('Nomor baris yang dikeluarkan (misal 3,6-8), atau ketik NIHIL bila tidak ada: ').strip()
    skip=set()
    if raw.upper()!='NIHIL':
        for token in raw.split(','):
            if not re.fullmatch(r'\d+(-\d+)?',token.strip()):
                stop('Format nomor baris tidak sesuai. Jalankan ulang.')
            nums=list(map(int,token.split('-')))
            if not 2<=nums[0]<=nums[-1]<=len(rows)+1: stop('Nomor baris di luar batas.')
            skip.update(range(nums[0],nums[-1]+1))
    print('Baris yang kamu keluarkan:', sorted(skip))
    if input('Apakah sisanya berasal dari responden asli yang mengisi sendiri? Ketik YA untuk melanjutkan: ').strip().upper()!='YA':
        stop('Periksa asal data terlebih dahulu. Tidak ada data yang ditulis.')
    allowed=[{'Laki-laki','Perempuan'},{'SMA/Sederajat','Diploma/S1','S2/S3'},{'Pelajar/Mahasiswa','Karyawan','Wirausaha/Lainnya'},{'Ya','Tidak'}]
    valid=[]; rejected=[]; seen={}
    for i,r in enumerate(rows,2):
        if i in skip: continue
        r=[x.strip() for x in r]
        if len(r)!=9 or not all(r) or r[1]!='Ya, saya bersedia.':
            rejected.append(i); continue
        try:
            age=int(r[2]); hours=float(r[3].replace(',','.')); accounts=int(r[4])
            if not (17<=age<=70 and 0<=hours<=24 and 1<=accounts<=50): raise ValueError
            if not all(x in a for x,a in zip(r[5:],allowed)): raise ValueError
        except ValueError:
            rejected.append(i); continue
        key=(age,hours,accounts,*r[5:])
        if key in seen: print('Jawaban sama pada baris',seen[key], 'dan',i,'; periksa sumbernya, tidak dihapus otomatis.')
        seen[key]=i
        valid.append([f'R{len(valid)+1:03}',r[0],*key])
    print('Baris tanpa persetujuan, tidak lengkap, atau di luar ketentuan:',rejected)
    print('Jumlah setelah penyaringan:',len(valid))
    if len(valid)<30: stop(f'Masih kurang {30-len(valid)} respons valid. Tambah responden asli, ekspor ulang, lalu ulangi penyaringan. Tidak membuat CSV eksperimen.')
    if len(set(r[-1] for r in valid))<2: stop('SA hanya memiliki satu kelas. Periksa data sebelum evaluasi klasifikasi.')
    dest=root/'data'; dest.mkdir(exist_ok=True)
    csvpath=dest/'primer_raw.csv'
    if csvpath.exists(): stop('data/primer_raw.csv sudah ada. Simpan cadangannya dengan nama lain sebelum menjalankan ulang.')
    cols='kode_responden waktu_isi usia jam_internet jumlah_akun gender pendidikan pekerjaan lupa_logout'.split()
    with csvpath.open('x',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(valid)
    summary=[f'Isian awal: {len(rows)}',f'Dikeluarkan manual: {len(skip)}',f'Tidak lolos pemeriksaan otomatis: {len(rejected)}',f'Jumlah akhir: {len(valid)}']
    for k in range(2,9):
        vals=[r[k] for r in valid]
        if k<5: summary.append(f'{cols[k]}: min {min(vals)}, maks {max(vals)}, rata-rata {statistics.mean(vals):.2f}, simpangan baku sampel {statistics.stdev(vals):.2f}')
        else: summary.append(cols[k]+': '+', '.join(f'{v} = {n} ({100*n/len(vals):.1f}%)' for v,n in Counter(vals).items()))
    summaryfile=dest/('deskriptif_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.txt')
    summaryfile.write_text('\n'.join(summary),encoding='utf-8')
    print('\n'.join(summary)); print('Tersimpan:',csvpath,summaryfile)
if __name__=='__main__': main()
