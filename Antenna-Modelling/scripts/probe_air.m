% probe_air.m
% Find the resonant length and a 50 ohm feed for the suspended patch.

function probe_air()

    cfg = project_config();
    f0 = cfg.f0;
    sub = substrates('air', cfg);

    fprintf('resonance scan at feed = 0.40 L\n');
    for L = [0.166 0.170 0.172 0.174 0.176]
        p = build(sub, L, 0.40 * L);
        z = impedance(p, f0);
        s = sparameters(p, f0);
        fprintf('  L=%6.1f mm: Z=%7.1f %+8.1fj  S11=%6.2f dB\n', ...
            L * 1e3, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end

    fprintf('\nfeed scan at L = 0.172 m\n');
    for frac = [0.10 0.20 0.30 0.38 0.44 0.47]
        p = build(sub, 0.172, frac * 0.172);
        z = impedance(p, f0);
        s = sparameters(p, f0);
        fprintf('  feed=%.2fL: R=%7.1f X=%+8.1f  S11=%6.2f dB\n', ...
            frac, real(z), imag(z), ...
            20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end

function p = build(sub, L, feed)

    p = patchMicrostrip;
    p.Substrate = sub;
    p.Height = sub.Thickness;
    p.GroundPlaneLength = 0.30;
    p.GroundPlaneWidth = 0.25;
    p.Width = 0.050;
    p.Length = L;
    p.FeedOffset = [feed, 0];
end
