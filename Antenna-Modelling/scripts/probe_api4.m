% probe_api4.m
% Fourth probe: feed offset toward the radiating edge, and timing.

function probe_api4()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    p = patchMicrostrip;
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.GroundPlaneLength = 0.25;
    p.GroundPlaneWidth = 0.20;
    p.Length = 0.082;
    p.Width = 0.099;

    fprintf('feed sweep, L=82 mm W=99 mm:\n');
    tAll = tic;
    for fo = (26:2:40)
        p2 = p;
        p2.FeedOffset = [fo * 1e-3 0];
        t = tic;
        z = impedance(p2, 865e6);
        s = sparameters(p2, 865e6);
        fprintf('  feed=%2.0f mm  S11=%6.2f dB  Zin=%6.1f %+7.1fj  (%.1f s)\n', ...
            fo, 20 * log10(abs(s.Parameters(1, 1, 1))), ...
            real(z), imag(z), toc(t));
    end
    fprintf('total for sweep: %.1f s\n', toc(tAll));

    fprintf('\nS11 across the band at feed=38 mm:\n');
    p3 = p;
    p3.FeedOffset = [38e-3 0];
    f = linspace(840e6, 890e6, 21);
    s = sparameters(p3, f);
    s11 = 20 * log10(abs(squeeze(s.Parameters(1, 1, :))));
    [mn, imn] = min(s11);
    fprintf('  min %.2f dB at %.1f MHz; at 865: %.2f dB\n', ...
        mn, f(imn) / 1e6, interp1(f, s11, 865e6));
end
