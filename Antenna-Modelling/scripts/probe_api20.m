% probe_api20.m
% Twentieth probe: thick FR4 (6.4 mm) to raise the resonant resistance.

function probe_api20()

    d = dielectric('FR4');
    d.Thickness = 6.4e-3;

    base = patchMicrostrip;
    base.Substrate = d;
    base.Height = 6.4e-3;
    base.GroundPlaneLength = 0.30;
    base.GroundPlaneWidth = 0.24;
    base.Width = 0.100;

    feed = 30e-3;

    fprintf('h=6.4 mm, W=100 mm, feed=%.0f mm:\n', feed * 1e3);
    for L = [0.074 0.078 0.082 0.086]
        p = base;
        p.Length = L;
        p.FeedOffset = [min(feed, 0.45 * L), 0];
        z = impedance(p, 865e6);
        fprintf('  L=%3.0f mm: Z=%6.1f %+7.1fj\n', L * 1e3, real(z), imag(z));
    end

    fprintf('\nfeed scan at L=82 mm:\n');
    for f = [16 22 28 34]
        p = base;
        p.Length = 0.082;
        p.FeedOffset = [min(f * 1e-3, 0.45 * 0.082), 0];
        z = impedance(p, 865e6);
        s = sparameters(p, 865e6);
        fprintf('  feed=%2.0f mm: Z=%6.1f %+7.1fj  S11=%6.2f dB\n', ...
            f, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end
