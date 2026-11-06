% probe_load_sweep.m
% A single-frequency lumped load breaks the S11 sweep. Find a broadband form.

function probe_load_sweep()

    f0 = 865e6;
    f = linspace(840e6, 890e6, 21);
    L = 39.9e-9;

    base = monopole;
    base.Height = 0.210;
    base.Width = 2e-3;
    base.GroundPlaneLength = 0.12;
    base.GroundPlaneWidth = 0.12;

    fprintf('A) impedance only, no Frequency field\n');
    try
        a = base;
        a.Load = lumpedElement('Impedance', 1i * 2 * pi * f0 * L);
        s = sparameters(a, f);
        fprintf('   sweep ok: %d points, S11@865 = %.2f dB\n', ...
            numel(s.Frequencies), ...
            20 * log10(abs(s.Parameters(1, 1, find(s.Frequencies == f0, 1)))));
    catch err
        fprintf('   failed: %s\n', err.message);
    end

    fprintf('\nB) vector impedance over the sweep frequencies\n');
    try
        b = base;
        Z = 1i * 2 * pi * f * L;
        b.Load = lumpedElement('Impedance', Z, 'Frequency', f);
        s = sparameters(b, f);
        idx = find(abs(s.Frequencies - f0) < 1, 1);
        fprintf('   sweep ok: S11@865 = %.2f dB\n', ...
            20 * log10(abs(s.Parameters(1, 1, idx))));
    catch err
        fprintf('   failed: %s\n', err.message);
    end

    fprintf('\nC) single-frequency load, sweep (expected to fail)\n');
    try
        c = base;
        c.Load = lumpedElement('Impedance', 1i * 2 * pi * f0 * L, 'Frequency', f0);
        s = sparameters(c, f);
        fprintf('   sweep ok: %d points\n', numel(s.Frequencies));
    catch err
        fprintf('   failed: %s\n', err.message);
    end
end
