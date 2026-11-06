% probe_api5.m
% Fifth probe: 2.4 GHz sanity check, impedance trend, mesh coarsening.

function probe_api5()

    fprintf('\n--- 2.4 GHz sanity check ---\n');
    d = dielectric('FR4');
    d.Thickness = 1.6e-3;
    p = patchMicrostrip;
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.GroundPlaneLength = 100e-3;
    p.GroundPlaneWidth = 80e-3;
    t = tic;
    pd = design(p, 2.4e9);
    s = sparameters(pd, 2.4e9);
    fprintf('L=%.1f W=%.1f feed=%.1f  S11@2.4=%.2f dB  (%.1f s)\n', ...
        pd.Length * 1e3, pd.Width * 1e3, pd.FeedOffset(1) * 1e3, ...
        20 * log10(abs(s.Parameters(1, 1, 1))), toc(t));

    fprintf('\n--- impedance trend at 865, L=82 feed=38 ---\n');
    p2 = p;
    p2.GroundPlaneLength = 250e-3;
    p2.GroundPlaneWidth = 200e-3;
    p2.Length = 0.082;
    p2.Width = 0.099;
    p2.FeedOffset = [38e-3 0];
    for f = [850e6 865e6 880e6]
        z = impedance(p2, f);
        fprintf('  %.0f MHz: Z=%6.1f %+7.1fj\n', f / 1e6, real(z), imag(z));
    end

    fprintf('\n--- mesh coarsening ---\n');
    try
        meshconfig(p2, 'manual');
        mesh(p2, 'MaxEdgeLength', 5e-3);
        t = tic;
        z = impedance(p2, 865e6);
        fprintf('  manual 5 mm: Z=%6.1f %+7.1fj (%.1f s)\n', ...
            real(z), imag(z), toc(t));
    catch err
        fprintf('  mesh control failed: %s\n', err.message);
    end
end
