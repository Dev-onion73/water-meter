% probe_api10.m
% Tenth probe: default feed geometry, and scaling it with the patch.

function probe_api10()

    p0 = patchMicrostrip;
    fprintf('defaults: L=%.1f W=%.1f h=%.2f feedW=%.2f ground=%.1f feedOff=%s\n', ...
        p0.Length * 1e3, p0.Width * 1e3, p0.Height * 1e3, ...
        p0.FeedWidth * 1e3, p0.GroundPlaneLength * 1e3, ...
        mat2str(p0.FeedOffset * 1e3));

    scale = 1.75e9 / 865e6;
    L = 75e-3 * scale;
    W = 37.5e-3 * scale;
    G = 120e-3 * scale;
    fo = -18.75e-3 * scale;
    fw = p0.FeedWidth * scale;

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    p = patchMicrostrip('Length', L, 'Width', W, ...
        'GroundPlaneLength', G, 'GroundPlaneWidth', G, ...
        'FeedOffset', [fo 0], 'FeedWidth', fw);
    p.Substrate = d;
    p.Height = 1.6e-3;

    fprintf('\nscaled with feed width %.2f mm:\n', fw * 1e3);
    z = impedance(p, 865e6);
    s = sparameters(p, 865e6);
    fprintf('  Z=%7.1f %+8.1fj  S11=%6.2f dB\n', real(z), imag(z), ...
        20 * log10(abs(s.Parameters(1, 1, 1))));

    fprintf('\nresonance scan (length):\n');
    for Ls = [L * 0.9, L, L * 1.1]
        q = p;
        q.Length = Ls;
        q.FeedOffset = [min(fo, -Ls / 4) 0];
        z = impedance(q, 865e6);
        fprintf('  L=%6.1f mm: Z=%7.1f %+8.1fj\n', Ls * 1e3, real(z), imag(z));
    end
end
