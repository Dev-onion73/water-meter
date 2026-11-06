% probe_a0.m
% Model the datasheet antenna: 210 mm vertical rubber-duck, 2.2 dBi,
% VSWR < 1.5, vertical polarisation, HPBW 25 deg in elevation.

function probe_a0()

    c0 = 299792458;
    lam = c0 / 865e6;
    fprintf('lambda = %.1f mm, 210 mm = %.3f lambda\n\n', lam * 1e3, 0.210 / lam);

    heights = [0.190 0.200 0.210 0.220];
    for h = heights
        m = monopole;
        m.Height = h;
        m.Width = 2e-3;
        m.GroundPlaneLength = 0.12;
        m.GroundPlaneWidth = 0.12;

        z = impedance(m, 865e6);
        s = sparameters(m, 865e6);
        g = 20 * log10(abs(s.Parameters(1, 1, 1)));
        vswr = (1 + abs(s.Parameters(1, 1, 1))) / (1 - abs(s.Parameters(1, 1, 1)));
        gain = peakRadiation(m, 865e6);

        [~, ~, el] = pattern(m, 865e6);
        fprintf('h=%.0f mm (%.3f lam): Z=%6.1f %+7.1fj  S11=%6.2f dB  VSWR=%.2f  gain=%.2f dBi\n', ...
            h * 1e3, h / lam, real(z), imag(z), g, vswr, gain);
    end

    fprintf('\n--- ground plane size at h = 210 mm ---\n');
    for G = [0.06 0.12 0.20]
        m = monopole;
        m.Height = 0.210;
        m.Width = 2e-3;
        m.GroundPlaneLength = G;
        m.GroundPlaneWidth = G;
        z = impedance(m, 865e6);
        s = sparameters(m, 865e6);
        gain = peakRadiation(m, 865e6);
        fprintf('ground=%.0f mm: Z=%6.1f %+7.1fj  S11=%.2f dB  gain=%.2f dBi\n', ...
            G * 1e3, real(z), imag(z), ...
            20 * log10(abs(s.Parameters(1, 1, 1))), gain);
    end
end
