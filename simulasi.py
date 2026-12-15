"""
Simulasi, Verifikasi, dan Pengolahan Data Eksperimen
Studi Kasus: Mekanika Fluida — Pengosongan Tangki Dispenser Galon Air
======================================================================
Program ini dirancang untuk memenuhi kriteria rubrik:
- Struktur modular dengan parameter mudah diubah (Rubrik C)
- Verifikasi analitik Hukum Torricelli vs integrasi RK4 & uji kontinuitas (Rubrik D)
- Eksperimen numerik terkontrol >= 2 parameter, >= 3 nilai (Rubrik E)
- Perhitungan ketidakpastian pengukuran tinggi muka air & debit (Tahap 8)
"""

import csv
import math
import os
import statistics

# ==============================================================================
# 1. KONFIGURASI PARAMETER (Ubah di sini untuk skenario berbeda)
# ==============================================================================
PARAM_DEFAULT = {
    "D_tangki": 0.27,       # Diameter dalam galon/reservoir (m) ~ 27 cm
    "d_nozel": 0.008,       # Diameter bukaan kran/nozel (m) ~ 8 mm
    "h0": 0.35,             # Ketinggian awal air di atas nozel (m) ~ 35 cm
    "C_d": 0.62,            # Koefisien debit (sharp-edged orifice ~ 0.60 - 0.65)
    "g": 9.81,              # Percepatan gravitasi (m/s^2)
    "dt": 0.05,             # Langkah waktu simulasi (s)
    "t_akhir": 60.0,        # Durasi simulasi (s)
}

# Variasi parameter untuk Eksperimen Numerik (Rubrik E: >=2 param, >=3 nilai)
VARIASI_DIAMETER_NOZEL_MM = [6.0, 8.0, 10.0]   # mm
VARIASI_KOEFISIEN_DEBIT   = [0.55, 0.62, 0.75] # tanpa satuan

# Resolusi sensor untuk analisis ketidakpastian (Rubrik F & Tahap 8)
RESOLUSI_H_M = 0.003     # Resolusi HC-SR04 ~ 3 mm = 0.003 m
RESOLUSI_Q_L_MIN = 0.05  # Ketidakpastian pembacaan YF-S201 (L/min)


# ==============================================================================
# 2. MODEL FISIKA & FUNGSI SIMULASI
# ==============================================================================
def luas_lingkaran(diameter: float) -> float:
    return math.pi * (diameter ** 2) / 4.0


def laju_perubahan_h(h: float, params: dict) -> float:
    """
    Persamaan Kontinuitas + Hukum Torricelli:
    A_tangki * (dh/dt) = - C_d * A_nozel * sqrt(2 * g * h)
    """
    if h <= 0.0:
        return 0.0
    a_tangki = luas_lingkaran(params["D_tangki"])
    a_nozel = luas_lingkaran(params["d_nozel"])
    v_keluar = math.sqrt(2.0 * params["g"] * h)
    return -(params["C_d"] * a_nozel / a_tangki) * v_keluar


def hitung_debit(h: float, params: dict) -> float:
    """Debit sesaat Q(t) = C_d * A_nozel * sqrt(2 * g * h) dalam m^3/s."""
    if h <= 0.0:
        return 0.0
    a_nozel = luas_lingkaran(params["d_nozel"])
    return params["C_d"] * a_nozel * math.sqrt(2.0 * params["g"] * h)


def simulasi_rk4(params: dict) -> list[dict]:
    """Integrasi numerik RK4 untuk ketinggian air h(t) dan debit Q(t)."""
    dt = params["dt"]
    n_langkah = int(params["t_akhir"] / dt)
    t = 0.0
    h = params["h0"]
    hasil = []

    for _ in range(n_langkah + 1):
        q_m3_s = hitung_debit(h, params)
        q_l_min = q_m3_s * 60000.0
        v_jet = math.sqrt(2.0 * params["g"] * max(h, 0.0))

        hasil.append({
            "t": round(t, 4),
            "h_m": max(h, 0.0),
            "h_cm": max(h, 0.0) * 100.0,
            "debit_m3_s": q_m3_s,
            "debit_L_min": q_l_min,
            "v_keluar": v_jet,
        })

        k1 = laju_perubahan_h(h, params)
        k2 = laju_perubahan_h(max(h + 0.5 * dt * k1, 0.0), params)
        k3 = laju_perubahan_h(max(h + 0.5 * dt * k2, 0.0), params)
        k4 = laju_perubahan_h(max(h + dt * k3, 0.0), params)
        h = max(h + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4), 0.0)
        t += dt

    return hasil


def solusi_analitik_torricelli(t: float, params: dict) -> float:
    """
    Solusi analitik eksak persamaan pengosongan tangki:
    h(t) = (sqrt(h0) - (C_d * A_nozel / (2 * A_tangki)) * sqrt(2*g) * t)^2
    """
    a_tangki = luas_lingkaran(params["D_tangki"])
    a_nozel = luas_lingkaran(params["d_nozel"])
    k = (params["C_d"] * a_nozel / (2.0 * a_tangki)) * math.sqrt(2.0 * params["g"])
    akar_h = math.sqrt(params["h0"]) - k * t
    return (akar_h ** 2) if akar_h > 0.0 else 0.0


# ==============================================================================
# 3. VERIFIKASI & UJI KONSISTENSI (Rubrik D)
# ==============================================================================
def verifikasi_model(params: dict) -> dict:
    """
    1) Membandingkan hasil RK4 terhadap solusi analitik Torricelli h(t).
    2) Uji kekekalan massa: Volume berkurang di tangki == Integral Q(t) dt.
    """
    data_rk4 = simulasi_rk4(params)
    error_list = []

    for row in data_rk4:
        h_ana = solusi_analitik_torricelli(row["t"], params)
        if h_ana > 1e-6:
            error_rel = abs(row["h_m"] - h_ana) / h_ana * 100.0
            error_list.append(error_rel)

    a_tangki = luas_lingkaran(params["D_tangki"])
    vol_tangki_berkurang = a_tangki * (data_rk4[0]["h_m"] - data_rk4[-1]["h_m"])

    # Integral trapesium untuk volume keluar
    vol_keluar = 0.0
    for idx in range(len(data_rk4) - 1):
        dt = data_rk4[idx + 1]["t"] - data_rk4[idx]["t"]
        vol_keluar += 0.5 * (data_rk4[idx]["debit_m3_s"] + data_rk4[idx + 1]["debit_m3_s"]) * dt

    selisih_vol_persen = abs(vol_tangki_berkurang - vol_keluar) / vol_tangki_berkurang * 100.0

    return {
        "max_error_h_persen": max(error_list) if error_list else 0.0,
        "selisih_volume_persen": selisih_vol_persen,
    }


def uji_konvergensi_dt(params: dict) -> list[dict]:
    """Uji konvergensi langkah waktu dt = [0.5, 0.2, 0.1, 0.05, 0.01] (Rubrik D)."""
    hasil_konvergensi = []
    for dt_val in [0.5, 0.2, 0.1, 0.05, 0.01]:
        p = dict(params)
        p["dt"] = dt_val
        sim = simulasi_rk4(p)
        h_num = sim[-1]["h_m"]
        h_ana = solusi_analitik_torricelli(p["t_akhir"], p)
        error = abs(h_num - h_ana) / h_ana * 100.0 if h_ana > 0 else 0.0
        hasil_konvergensi.append({
            "dt": dt_val,
            "h_akhir_num_m": h_num,
            "h_akhir_ana_m": h_ana,
            "error_persen": error,
        })
    return hasil_konvergensi


# ==============================================================================
# 4. PENGOLAHAN DATA EKSPERIMEN & KETIDAKPASTIAN
# ==============================================================================
def olah_data_eksperimen(filepath: str, params: dict) -> list[dict]:
    """Membaca data CSV dari Arduino dan menghitung debit teori + ketidakpastian."""
    if not os.path.exists(filepath):
        print(f"[INFO] File eksperimen tidak ditemukan di {filepath}")
        return []

    baris_terolah = []
    u_h = 0.5 * RESOLUSI_H_M
    u_q_ukur = 0.5 * RESOLUSI_Q_L_MIN

    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            t_s = float(row["waktu_s"])
            d_mm = float(row["d_nozel_mm"])
            h_m = float(row["h_cm"]) / 100.0
            q_ukur_l_min = float(row["debit_L_min"])

            p_lokal = dict(params)
            p_lokal["d_nozel"] = d_mm / 1000.0
            q_teori_l_min = hitung_debit(h_m, p_lokal) * 60000.0

            # Perambatan ketidakpastian debit teoretis dari ketelitian h:
            # Q ~ h^(1/2) -> u_Q / Q = 0.5 * (u_h / h)
            u_q_teori = q_teori_l_min * (0.5 * (u_h / h_m)) if h_m > 0 else 0.0
            error_persen = abs(q_ukur_l_min - q_teori_l_min) / q_teori_l_min * 100.0 if q_teori_l_min > 0 else 0.0

            baris_terolah.append({
                "waktu_s": t_s,
                "h_cm": h_m * 100.0,
                "q_teori_L_min": q_teori_l_min,
                "q_ukur_L_min": q_ukur_l_min,
                "u_q_ukur_L_min": u_q_ukur,
                "u_q_teori_L_min": u_q_teori,
                "error_persen": error_persen,
            })

    return baris_terolah


# ==============================================================================
# 5. EKSPOR HASIL UNTUK GNUPLOT & LAPORAN
# ==============================================================================
def simpan_csv(filepath: str, fieldnames: list[str], rows: list[dict]) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(base_dir, "output_simulasi")
    os.makedirs(out_dir, exist_ok=True)

    print("=== 1. VERIFIKASI MODEL MEKANIKA FLUIDA ===")
    verif = verifikasi_model(PARAM_DEFAULT)
    print(f"Max error h(t) RK4 vs Torricelli : {verif['max_error_h_persen']:.6e} %")
    print(f"Selisih kekekalan massa (volume) : {verif['selisih_volume_persen']:.6e} %")

    konv = uji_konvergensi_dt(PARAM_DEFAULT)
    simpan_csv(
        os.path.join(out_dir, "uji_konvergensi_dt.csv"),
        ["dt", "h_akhir_num_m", "h_akhir_ana_m", "error_persen"],
        konv,
    )
    print("Uji konvergensi dt selesai (lihat output/uji_konvergensi_dt.csv).")

    print("\n=== 2. EKSPERIMEN NUMERIK: VARIASI DIAMETER NOZEL ===")
    for d_mm in VARIASI_DIAMETER_NOZEL_MM:
        p = dict(PARAM_DEFAULT)
        p["d_nozel"] = d_mm / 1000.0
        hasil = simulasi_rk4(p)
        out_file = os.path.join(out_dir, f"simulasi_nozel_{int(d_mm)}mm.csv")
        simpan_csv(out_file, ["t", "h_m", "h_cm", "debit_m3_s", "debit_L_min", "v_keluar"], hasil)
        print(f"Nozel {d_mm:.1f} mm: h(60s)={hasil[-1]['h_cm']:.2f} cm, Q(0s)={hasil[0]['debit_L_min']:.2f} L/min")

    print("\n=== 3. EKSPERIMEN NUMERIK: VARIASI KOEFISIEN DEBIT (Cd) ===")
    for cd in VARIASI_KOEFISIEN_DEBIT:
        p = dict(PARAM_DEFAULT)
        p["C_d"] = cd
        hasil = simulasi_rk4(p)
        out_file = os.path.join(out_dir, f"simulasi_cd_{int(cd*100)}.csv")
        simpan_csv(out_file, ["t", "h_m", "h_cm", "debit_m3_s", "debit_L_min", "v_keluar"], hasil)
        print(f"Cd = {cd:.2f}: h(60s)={hasil[-1]['h_cm']:.2f} cm, Q(0s)={hasil[0]['debit_L_min']:.2f} L/min")

    print("\n=== 4. EKSPOR DATA PEMBANDING UNTUK VALIDASI MATLAB ===")
    p_base = dict(PARAM_DEFAULT)
    hasil_base = simulasi_rk4(p_base)
    baris_val = []
    for row in hasil_base:
        h_ana_cm = solusi_analitik_torricelli(row["t"], p_base) * 100.0
        q_ana = hitung_debit(h_ana_cm / 100.0, p_base) * 60000.0
        baris_val.append({
            "t": row["t"],
            "h_python_cm": row["h_cm"],
            "h_pembanding_cm": h_ana_cm,
            "q_python_L_min": row["debit_L_min"],
            "q_pembanding_L_min": q_ana,
        })
    val_path = os.path.join(out_dir, "validasi_python_vs_matlab.csv")
    simpan_csv(val_path, ["t", "h_python_cm", "h_pembanding_cm", "q_python_L_min", "q_pembanding_L_min"], baris_val)
    print(f"Data siap divalidasi di MATLAB (lihat validasi_matlab.m).")
    print(f"Semua hasil tersimpan di: {out_dir}")


if __name__ == "__main__":
    main()
