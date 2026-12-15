# Skrip Gnuplot — Mekanika Fluida Dispenser Galon
# Jalankan dari folder 02_mekanika_fluida_dispenser/:
#   gnuplot plot.gp

set datafile separator ","
set grid lw 1 lc rgb "#dddddd"
set key top right box opaque

system("mkdir grafik 2>nul")

# ------------------------------------------------------------------------------
# Grafik 1: Penurunan Ketinggian Air h(t) untuk Variasi Diameter Nozel
# ------------------------------------------------------------------------------
set terminal pngcairo size 900,550 enhanced font "Arial,11"
set output "grafik/grafik1_variasi_nozel.png"
set title "Pengaruh Diameter Nozel terhadap Penurunan Ketinggian Air h(t)"
set xlabel "Waktu t (s)"
set ylabel "Ketinggian Permukaan Air h (cm)"

plot "output_simulasi/simulasi_nozel_6mm.csv" every ::1 using 1:3 with lines lw 2.5 lc rgb "#1f77b4" title "d_nozel = 6 mm", \
     "output_simulasi/simulasi_nozel_8mm.csv" every ::1 using 1:3 with lines lw 2.5 lc rgb "#ff7f0e" title "d_nozel = 8 mm", \
     "output_simulasi/simulasi_nozel_10mm.csv" every ::1 using 1:3 with lines lw 2.5 lc rgb "#2ca02c" title "d_nozel = 10 mm"

# ------------------------------------------------------------------------------
# Grafik 2: Debit Aliran Q(t) untuk Variasi Koefisien Debit (Cd)
# ------------------------------------------------------------------------------
set output "grafik/grafik2_variasi_cd.png"
set title "Pengaruh Koefisien Debit (C_d) terhadap Debit Aliran Q(t)"
set xlabel "Waktu t (s)"
set ylabel "Debit Aliran Q (L/menit)"

plot "output_simulasi/simulasi_cd_55.csv" every ::1 using 1:5 with lines lw 2.5 lc rgb "#d62728" title "C_d = 0.55", \
     "output_simulasi/simulasi_cd_62.csv" every ::1 using 1:5 with lines lw 2.5 lc rgb "#9467bd" title "C_d = 0.62", \
     "output_simulasi/simulasi_cd_75.csv" every ::1 using 1:5 with lines lw 2.5 lc rgb "#8c564b" title "C_d = 0.75"

# ------------------------------------------------------------------------------
# Grafik 3: Validasi Silang Python (RK4) vs Pembanding (MATLAB ode45 / Analitik)
# ------------------------------------------------------------------------------
set output "grafik/grafik3_validasi_matlab.png"
set title "Validasi Pengosongan Tangki: Python (RK4) vs Pembanding (MATLAB/Analitik)"
set xlabel "Waktu t (s)"
set ylabel "Ketinggian Permukaan Air h (cm)"
set key top right box opaque

plot "output_simulasi/validasi_python_vs_matlab.csv" every ::1 using 1:2 with lines lw 3.0 lc rgb "#1f77b4" title "Python (RK4)", \
     "output_simulasi/validasi_python_vs_matlab.csv" every ::25 using 1:3 with points pt 7 ps 1.1 lc rgb "#d62728" title "Pembanding (MATLAB ode45 / Analitik)"
