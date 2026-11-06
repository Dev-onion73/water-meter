% probe_air2.m
% A suspended patch needs more gap and more width than the 5 mm / 50 mm case
% to reach 50 ohm. Scan 10 mm gap, 100 mm wide.

function probe_air2()

    cfg = project_config();
    f0 = cfg.f0;

    sub = dielectric('Air');
    sub.Thickness = 10e-3;
    sub.EpsilonR = 1.0;
    sub.LossTangent = 0;

    fprintf('h = 10 mm, W = 100 mm\n');
    for L = [0.150 0.160 0.165 0.170]
        p = build(sub, L, 100e-3, 0.30 * L);
        z = impedance(p, f0);
        s = sparameters(p, f0);
        fprintf('  L=%6.1f @0.30L: Z=%7.1f %+8.1fj  S11=%6.2f dB\n', ...
            L * 1e3, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end

    fprintf('\nfeed scan at L = 160 mm\n');
    for frac = [0.15 0.22 0.30 0.38 0.45]
        p = build(sub, 0.160, 100e-3, frac * 0.160);
        z = impedance(p, f0);
        s = sparameters(p, f0);
        fprintf('  feed=%.2fL: R=%7.1f X=%+8.1f  S11=%6.2f dB\n', ...
            frac, real(z), imag(z), ...
            20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end

function p = build(sub, L, W, feed)

    p = patchMicrostrip;
    p.Substrate = sub;
    p.Height = sub.Thickness;
    p.GroundPlaneLength = 0.30;
    p.GroundPlaneWidth = 0.25;
    p.Width = W;
    p.Length = L;
    p.FeedOffset = [feed, 0];
end
