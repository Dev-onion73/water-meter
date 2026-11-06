% probe_api3.m
% Third probe: substrate thickness, resonance tuning, solve timing.

function probe_api3()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    p = patchMicrostrip;
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.GroundPlaneLength = 0.25;
    p.GroundPlaneWidth = 0.20;

    pd = design(p, 865e6);
    fprintf('design: L=%.2f W=%.2f feed=%.2f height=%.3f mm\n', ...
        pd.Length * 1e3, pd.Width * 1e3, pd.FeedOffset(1) * 1e3, pd.Height * 1e3);

    t = tic;
    s = sparameters(pd, 865e6);
    fprintf('single solve: %.2f s, S11=%.2f dB\n', toc(t), ...
        20 * log10(abs(s.Parameters(1, 1, 1))));

    z = impedance(pd, 865e6);
    fprintf('Zin: %.1f %+.1fj ohm\n', real(z), imag(z));

    fprintf('\nresonance vs length (feed fixed):\n');
    for L = (0.070:0.004:0.090)
        p2 = pd;
        p2.Length = L;
        s2 = sparameters(p2, 865e6);
        z2 = impedance(p2, 865e6);
        fprintf('  L=%.0f mm  S11=%6.2f dB  Zin=%6.1f %+7.1fj\n', ...
            L * 1e3, 20 * log10(abs(s2.Parameters(1, 1, 1))), real(z2), imag(z2));
    end

    fprintf('\nfeed sweep at best length:\n');
    p3 = pd;
    p3.Length = 0.082;
    for fo = (4:4:24)
        p4 = p3;
        p4.FeedOffset = [fo * 1e-3 0];
        s4 = sparameters(p4, 865e6);
        z4 = impedance(p4, 865e6);
        fprintf('  feed=%2.0f mm  S11=%6.2f dB  Zin=%6.1f %+7.1fj\n', ...
            fo, 20 * log10(abs(s4.Parameters(1, 1, 1))), real(z4), imag(z4));
    end
end
