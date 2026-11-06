% probe_api22.m
% Twenty-second probe: W=50 mm patch, length scan for resonance near 50 ohm.

function probe_api22()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    base = patchMicrostrip;
    base.Substrate = d;
    base.Height = 1.6e-3;
    base.GroundPlaneLength = 0.22;
    base.GroundPlaneWidth = 0.16;
    base.Width = 0.050;

    fprintf('W=50 mm, h=1.6 mm, feed=0.45L:\n');
    for L = [0.070 0.073 0.076 0.079 0.082]
        p = base;
        p.Length = L;
        p.FeedOffset = [0.45 * L, 0];
        z = impedance(p, 865e6);
        s = sparameters(p, 865e6);
        fprintf('  L=%3.0f mm: Z=%6.1f %+7.1fj  S11=%6.2f dB\n', ...
            L * 1e3, real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end
