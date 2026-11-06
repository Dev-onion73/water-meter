% probe_api9.m
% Ninth probe: the documented example scaled to 865 MHz, two substrate heights.

function probe_api9()

    scale = 1.75e9 / 865e6;

    L = 75e-3 * scale;
    W = 37.5e-3 * scale;
    G = 120e-3 * scale;
    fo = -18.75e-3 * scale;

    fprintf('scaled example: L=%.1f W=%.1f ground=%.1f feed=%.1f mm\n', ...
        L * 1e3, W * 1e3, G * 1e3, fo * 1e3);

    for h = [1.6e-3 6e-3]
        d = dielectric('FR4');
        d.Thickness = h;
        p = patchMicrostrip('Length', L, 'Width', W, ...
            'GroundPlaneLength', G, 'GroundPlaneWidth', G, ...
            'FeedOffset', [fo 0]);
        p.Substrate = d;
        p.Height = h;
        z = impedance(p, 865e6);
        s = sparameters(p, 865e6);
        fprintf('  h=%.1f mm: Z=%7.1f %+8.1fj  S11=%6.2f dB\n', ...
            h * 1e3, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end
