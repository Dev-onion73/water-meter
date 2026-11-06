% probe_api11.m
% Eleventh probe: substrate height effect, and the inset-fed variant.

function probe_api11()

    scale = 1.75e9 / 865e6;
    L = 75e-3 * scale;
    W = 37.5e-3 * scale;
    G = 120e-3 * scale;
    fo = -18.75e-3 * scale;
    fw = 2.0e-3 * scale;

    fprintf('scaled family: L=%.1f W=%.1f G=%.1f feed=%.1f feedW=%.1f mm\n', ...
        L * 1e3, W * 1e3, G * 1e3, fo * 1e3, fw * 1e3);

    for h = [1.6e-3 3.2e-3 6.0e-3]
        d = dielectric('FR4');
        d.Thickness = h;
        p = patchMicrostrip('Length', L, 'Width', W, ...
            'GroundPlaneLength', G, 'GroundPlaneWidth', G, ...
            'FeedOffset', [fo 0]);
        p.Substrate = d;
        p.Height = h;
        p.FeedWidth = fw;
        z = impedance(p, 865e6);
        s = sparameters(p, 865e6);
        fprintf('  h=%.1f mm: Z=%7.1f %+8.1fj  S11=%6.2f dB\n', ...
            h * 1e3, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end

    fprintf('\n--- inset-fed, FR4 1.6 mm ---\n');
    d = dielectric('FR4');
    d.Thickness = 1.6e-3;
    q = patchMicrostripInsetfed;
    q.Substrate = d;
    q.Height = 1.6e-3;
    q.GroundPlaneLength = 0.25;
    q.GroundPlaneWidth = 0.20;
    qd = design(q, 865e6);
    fprintf('  designed: L=%.1f W=%.1f strip=%.2f notchL=%.2f notchW=%.2f mm\n', ...
        qd.Length * 1e3, qd.Width * 1e3, qd.StripLineWidth * 1e3, ...
        qd.NotchLength * 1e3, qd.NotchWidth * 1e3);
    z = impedance(qd, 865e6);
    s = sparameters(qd, 865e6);
    fprintf('  Z=%7.1f %+8.1fj  S11=%6.2f dB\n', real(z), imag(z), ...
        20 * log10(abs(s.Parameters(1, 1, 1))));
end
