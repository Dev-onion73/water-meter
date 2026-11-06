% probe_a0_materials.m
% A0 with real conductors instead of PEC. The datasheet gives no metal type,
% so copper and brass bracket what a whip of this class uses.

function probe_a0_materials()

    cfg = project_config();
    f0 = cfg.f0;
    c0 = 299792458;
    lam = c0 / f0;

    metals = {'PEC', 'Copper', 'Brass', 'Aluminum'};

    fprintf('lambda = %.1f mm, radiator 210 mm\n\n', lam * 1e3);

    for k = 1:numel(metals)
        m = build(f0, metals{k});
        z = impedance(m, f0);
        s = sparameters(m, f0);
        s11 = 20 * log10(abs(s.Parameters(1, 1, 1)));
        eff = efficiency(m, f0);
        gain = peakRadiation(m, f0);

        fprintf('%-9s Z=%6.1f %+7.1fj  S11=%6.2f dB  eff=%.4f  gain=%6.2f dBi\n', ...
            metals{k}, real(z), imag(z), s11, eff, gain);
    end
end

function m = build(f0, condName)

    m = monopole;
    m.Height = 0.210;
    m.Width = 2e-3;
    m.GroundPlaneLength = 0.12;
    m.GroundPlaneWidth = 0.12;

    try
        m.Conductor = metal(condName);
    catch err
        fprintf('  metal("%s") rejected: %s\n', condName, err.message);
    end

    z0 = impedance(m, f0);
    L = -imag(z0) / (2 * pi * f0);
    fLoad = unique([f0]);
    m.Load = lumpedElement('Impedance', 1i * 2 * pi * fLoad * L, 'Frequency', fLoad);
end
