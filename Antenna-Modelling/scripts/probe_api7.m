% probe_api7.m
% Seventh probe: resonate the W=50 mm patch and measure its bandwidth.
% Note: FeedOffset must be set after Length (its maximum is Length/2).

function probe_api7()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    base = patchMicrostrip;
    base.Substrate = d;
    base.Height = 1.6e-3;
    base.GroundPlaneLength = 0.25;
    base.GroundPlaneWidth = 0.20;
    base.Width = 0.050;

    fprintf('length sweep at W=50, feed=0.46 L:\n');
    bestL = 0.082;
    bestX = inf;
    for L = [0.084 0.088 0.092 0.096 0.100]
        p2 = base;
        p2.Length = L;
        p2.FeedOffset = [0.46 * L, 0];
        z = impedance(p2, 865e6);
        fprintf('  L=%3.0f mm: Z=%6.1f %+7.1fj\n', L * 1e3, real(z), imag(z));
        if abs(imag(z)) < abs(bestX)
            bestX = imag(z);
            bestL = L;
        end
    end
    fprintf('best length: %.0f mm\n', bestL * 1e3);

    fprintf('\nband sweep at best length:\n');
    p3 = base;
    p3.Length = bestL;
    p3.FeedOffset = [0.46 * bestL, 0];
    f = linspace(830e6, 900e6, 29);
    s = sparameters(p3, f);
    s11 = 20 * log10(abs(squeeze(s.Parameters(1, 1, :))));
    [mn, imn] = min(s11);
    fprintf('  min %.2f dB at %.1f MHz\n', mn, f(imn) / 1e6);
    below = f(s11 <= -10);
    if isempty(below)
        fprintf('  no -10 dB crossing in 830-900 MHz\n');
    else
        fprintf('  -10 dB span: %.1f to %.1f MHz (%.1f MHz)\n', ...
            min(below) / 1e6, max(below) / 1e6, (max(below) - min(below)) / 1e6);
    end
end
