# Perbandingan PSO dan GA untuk differential privacy

Materi pendamping program [CITI Labs](https://github.com/citirg/dp-sensitivitas-pso-ga) pada revisi 83440ec5a78e41d64905601504aba02722b2fed5. Berkas ini memuat konfigurasi dan skrip tambahan yang disusun dengan bantuan ChatGPT. Program acuan dan data mentah tidak didistribusikan di repositori ini.

## Menjalankan
Salin kedua skrip dan isi configs/ ke salinan lokal proyek acuan. Pasang dependensi dari requirements.txt proyek acuan dalam virtual environment. Semua perintah berikut dijalankan dari direktori proyek acuan. Simpan data responden secara privat. Hanya masukan yang terkonfirmasi sah digunakan.

1. Siapkan data/respons.csv dari ekspor kuesioner. Jalankan python siapkan_primer.py dan periksa masukan. Hasil rujukan: 34 isian, 17 Ya dan 17 Tidak.
2. Jalankan perintah berikut:

    python dpkustom_latex.py --config configs/primer_logout.json --runs 30 --seed 1
    python unduh_data.py
    python dpkustom_latex.py --config configs/bank.json --runs 30 --seed 1
    python dpkustom_latex.py --config configs/compas.json --runs 30 --seed 1
    python dpkustom_latex.py --config configs/adult.json --runs 30 --seed 1
    python ablasi_compas.py

3. Abaikan waktu sebagai tolok ukur kesamaan lintas mesin. Versi hitung ulang primer: Python 3.12.16, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0 dan matplotlib 3.10.8. Perbandingan utama menggunakan COMPAS k=5, sedangkan ablasi memakai k=4. Eksekusi awal data sekunder memakai dpkustom.py; dpkustom_latex.py menambahkan keluaran gambar LaTeX.
