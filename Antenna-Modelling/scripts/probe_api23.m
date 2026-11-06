% probe_api23.m
% Twenty-third probe: refine L for resonance, then feed for 50 ohm.

function probe_api23()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    base = patchMicrostrip;
    base.Substrate = d;
    base.Height = 1.6e-3;
    base.GroundPlaneLength = 0.22;
    base.GroundPlaneWidth = 0.16;
    base.Width = 0.050;

    bestL = 0.080;
    bestX = inf;
    fprintf('refined length scan:\n');
    for L = [0.079 0.0795 0.080 0.0805 0.081]
        p = base;
        p.Length = L;
        p.FeedOffset = [0.45 * L, 0];
        z = impedance(p, 865e6);
        fprintf('  L=%.1f mm: Z=%6.1f %+7.1fj\n', L * 1e3, real(z), imag(z));
        if abs(imag(z)) < abs(bestX)
            bestX = imag(z);
            bestL = L;
        end
    end
    fprintf('best L: %.2f mm (X=%+.1f)\n', bestL * 1e3, bestX);

    fprintf('\nfeed scan at best L:\n');
    for frac = [0.30 0.36 0.40 0.44]
        p = base;
        p.Length = bestL;
        p.FeedOffset = [frac * bestL, 0];
        z = impedance(p, 865e6);
        s = sparameters(p, 865e6);
        fprintf('  feed=%.2fL: Z=%6.1f %+7.1fj  S11=%6.2f dB\n', ...
            frac, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end
