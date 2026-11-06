% probe_api18.m
% Eighteenth probe: FR4 3.2 mm, find resonance in L, then feed for 50 ohm.

function probe_api18()

    d = dielectric('FR4');
    d.Thickness = 3.2e-3;

    base = patchMicrostrip;
    base.Substrate = d;
    base.Height = 3.2e-3;
    base.GroundPlaneLength = 0.28;
    base.GroundPlaneWidth = 0.22;
    base.Width = 0.100;

    fprintf('resonance scan, h=3.2 mm, W=100 mm, feed=0.45L:\n');
    bestL = 0.078;
    bestX = inf;
    for L = [0.070 0.074 0.078 0.082]
        p = base;
        p.Length = L;
        p.FeedOffset = [0.45 * L, 0];
        z = impedance(p, 865e6);
        fprintf('  L=%3.0f mm: Z=%6.1f %+7.1fj\n', L * 1e3, real(z), imag(z));
        if abs(imag(z)) < abs(bestX)
            bestX = imag(z);
            bestL = L;
        end
    end
    fprintf('best L: %.0f mm (X=%+.1f)\n', bestL * 1e3, bestX);

    fprintf('\nfeed scan at L=%.0f mm:\n', bestL * 1e3);
    for frac = [0.10 0.20 0.30 0.40 0.46]
        p = base;
        p.Length = bestL;
        p.FeedOffset = [frac * bestL, 0];
        z = impedance(p, 865e6);
        s = sparameters(p, 865e6);
        fprintf('  feed=%.2fL (%4.1f mm): Z=%6.1f %+7.1fj  S11=%6.2f dB\n', ...
            frac, frac * bestL * 1e3, real(z), imag(z), ...
            20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end
