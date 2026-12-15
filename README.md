<<<<<<< HEAD
# Mekanika Fluida — Analisis Pengosongan Tangki Dispenser Galon Air

Proyek ini memodelkan dan mensimulasikan **dinamika aliran fluida dan pengosongan tangki** pada dispenser galon air menggunakan persamaan Bernoulli, Hukum Torricelli, dan persamaan kontinuitas untuk mengamati profil ketinggian air $h(t)$ serta debit keluaran $Q(t)$.

---

## Struktur Berkas

```text
02_mekanika_fluida_dispenser/
├── README.md
├── simulasi.py          # Mesin simulasi RK4, uji kekekalan volume, & ekspor CSV
├── validasi_matlab.m    # Validasi silang solver ode45 MATLAB vs Python RK4
├── plot.gp              # Skrip Gnuplot untuk menghasilkan 3 grafik PNG
├── grafik/
│   ├── grafik1_variasi_nozel.png
│   ├── grafik2_variasi_cd.png
│   └── grafik3_validasi_matlab.png
└── laporan.tex          # Laporan ilmiah lengkap (format 1 kolom LaTeX)
```

---

## Cara Mengubah Parameter Simulasi

Buka `simulasi.py` dan ubah dictionary `PARAM_DEFAULT` di bagian atas file:
- `D_tangki` (default `0.27` m): diameter dalam tangki/galon.
- `d_nozel` (default `0.008` m): diameter bukaan nozel kran (8 mm).
- `h0` (default `0.35` m): ketinggian awal permukaan air di atas nozel.
- `C_d` (default `0.62`): koefisien debit akibat kontraksi vena & gesekan kran.
- `g` (default `9.81` m/s²): percepatan gravitasi standar.

Variasi terkontrol diatur melalui `VARIASI_DIAMETER_NOZEL_MM = [6.0, 8.0, 10.0]` dan `VARIASI_KOEFISIEN_DEBIT = [0.55, 0.62, 0.75]`. *(Jika mengubah `PARAM_DEFAULT`, samakan juga nilainya di `validasi_matlab.m` sebelum validasi).*

---

## Cara Menjalankan

```powershell
# 1. Simulasi & verifikasi di Python (menghasilkan CSV di output_simulasi/)
python simulasi.py

# 2. Validasi silang di MATLAB (opsional, jalankan di Command Window MATLAB)
#    validasi_matlab

# 3. Buat 3 grafik PNG di folder grafik/
gnuplot plot.gp

# 4. Compile laporan LaTeX (atau unggah laporan.tex + grafik/ ke Overleaf)
pdflatex laporan.tex
pdflatex laporan.tex
```

---

## Ringkasan Hasil Verifikasi & Simulasi
- **Error RK4 vs Solusi Analitik Torricelli:** `7.599e-14 %`
- **Selisih Kekekalan Massa (Volume Tangki vs Integral Debit):** `5.656e-14 %`
- **Variasi Diameter Nozel (`C_d = 0.62`, `h0 = 35 cm`):**
  - `6.0 mm`: $Q(0\text{ s}) = 2{,}756\text{ L/min}$, $h(60\text{ s}) = 30{,}35\text{ cm}$
  - `8.0 mm`: $Q(0\text{ s}) = 4{,}900\text{ L/min}$, $h(60\text{ s}) = 26{,}97\text{ cm}$
  - `10.0 mm`: $Q(0\text{ s}) = 7{,}656\text{ L/min}$, $h(60\text{ s}) = 22{,}91\text{ cm}$
=======

>>>>>>> a98c5a16680d7d0f6740fc6f52f9e49c3b013d32
