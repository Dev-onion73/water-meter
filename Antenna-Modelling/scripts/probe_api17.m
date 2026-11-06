% probe_api17.m
% Seventeenth probe: what is the default substrate, and does a correct-size
% patch on it behave?

function probe_api17()

    p = patchMicrostrip;
    s = p.Substrate;
    fprintf('default substrate: name=%s er=%.3f tand=%.4f thickness=%.2f mm\n', ...
        s.Name, s.EpsilonR, s.LossTangent, s.Thickness * 1e3);
    fprintf('default patch: L=%.1f W=%.1f height=%.2f mm\n', ...
        p.Length * 1e3, p.Width * 1e3, p.Height * 1e3);

    c0 = 299792458;
    lam = c0 / 865e6;

    fprintf('\n--- patch sized for 865 MHz on the default substrate ---\n');
    q = patchMicrostrip('Length', 0.47 * lam, 'Width', 0.24 * lam, ...
        'GroundPlaneLength', 0.75 * lam, 'GroundPlaneWidth', 0.75 * lam, ...
        'FeedOffset', [-0.47 * lam / 4, 0]);
    z = impedance(q, 865e6);
    fprintf('  L=%.1f W=%.1f mm: Z=%8.2f %+9.2fj\n', ...
        0.47 * lam * 1e3, 0.24 * lam * 1e3, real(z), imag(z));

    fprintf('\n--- same, but on FR4 1.6 mm ---\n');
    d = dielectric('FR4');
    d.Thickness = 1.6e-3;
    r = q;
    r.Substrate = d;
    r.Height = 1.6e-3;
    z = impedance(r, 865e6);
    fprintf('  Z=%8.2f %+9.2fj\n', real(z), imag(z));
end
