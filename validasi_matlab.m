% Validasi Silang Model Mekanika Fluida: MATLAB (ode45) vs Python (RK4)
% Jalankan di MATLAB dari folder 02_mekanika_fluida_dispenser/:
%   validasi_matlab

clear; clc;

% 1. Parameter (harus sama dengan PARAM_DEFAULT di simulasi.py)
D_tangki = 0.27;   % m
d_nozel  = 0.008;  % m
h0       = 0.35;   % m
C_d      = 0.62;
g        = 9.81;   % m/s^2

A_tangki = pi * (D_tangki^2) / 4;
A_nozel  = pi * (d_nozel^2) / 4;

% 2. Baca hasil simulasi Python (Nozel 8 mm)
py_data = readtable('output_simulasi/simulasi_nozel_8mm.csv');
t_py    = py_data.t;
h_py    = py_data.h_cm;
q_py    = py_data.debit_L_min;

% 3. Selesaikan ODE Torricelli-Kontinuitas secara independen di MATLAB (ode45)
ode_fluida = @(t, h) -(C_d * A_nozel / A_tangki) * sqrt(2 * g * max(h, 0));
opts = odeset('RelTol', 1e-9, 'AbsTol', 1e-11);
[~, h_matlab_m] = ode45(ode_fluida, t_py, h0, opts);

h_matlab_cm = max(h_matlab_m, 0) * 100;
q_matlab    = (C_d * A_nozel * sqrt(2 * g * max(h_matlab_m, 0))) * 60000; % L/menit

% 4. Hitung metrik validasi
err_abs_h = abs(h_py - h_matlab_cm);
err_rel_h = (err_abs_h ./ max(h_matlab_cm, 1e-9)) * 100;
rmse_h    = sqrt(mean((h_py - h_matlab_cm).^2));
rmse_q    = sqrt(mean((q_py - q_matlab).^2));

fprintf('=== VALIDASI SILANG PYTHON (RK4) vs MATLAB (ode45) ===\n');
fprintf('RMSE ketinggian h(t) : %.6e cm\n', rmse_h);
fprintf('RMSE debit Q(t)      : %.6e L/menit\n', rmse_q);
fprintf('Max error rel. h(t)  : %.6e %%\n', max(err_rel_h));

% 5. Ekspor hasil validasi ke CSV untuk diplot oleh Gnuplot
T_out = table(t_py, h_py, h_matlab_cm, q_py, q_matlab, err_abs_h, err_rel_h, ...
    'VariableNames', {'t', 'h_python_cm', 'h_matlab_cm', 'q_python_L_min', 'q_matlab_L_min', 'err_abs_h_cm', 'err_rel_persen'});
writetable(T_out, 'output_simulasi/validasi_python_vs_matlab.csv');
fprintf('File validasi tersimpan di: output_simulasi/validasi_python_vs_matlab.csv\n');
