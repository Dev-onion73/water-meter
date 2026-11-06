% probe_api6.m
% Sixth probe: inset-fed patch, and a thicker substrate, to reach 50 ohm.

function probe_api6()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    fprintf('\n--- inset-fed, FR4 1.6 mm ---\n');
    try
        p = patchMicrostripInsetfed;
        p.Substrate = d;
        p.Height = 1.6e-3;
        p.GroundPlaneLength = 0.25;
        p.GroundPlaneWidth = 0.20;
        t = tic;
        pd = design(p, 865e6);
        fprintf('props: %s\n', strjoin(properties(pd), ', '));
        z = impedance(pd, 865e6);
        s = sparameters(pd, 865e6);
        fprintf('L=%.1f W=%.1f inset=%s feed=%s  Zin=%6.1f %+7.1fj  S11=%.2f dB (%.1f s)\n', ...
            pd.Length * 1e3, pd.Width * 1e3, ...
            mat2str(pd.InsetLength * 1e3), mat2str(pd.FeedOffset * 1e3), ...
            real(z), imag(z), 20 * log10(abs(s.Parameters(1, 1, 1))), toc(t));
    catch err
        fprintf('inset-fed failed: %s\n', err.message);
    end

    fprintf('\n--- thicker substrate, probe-fed ---\n');
    d2 = dielectric('FR4');
    d2.Thickness = 3.2e-3;
    p2 = patchMicrostrip;
    p2.Substrate = d2;
    p2.Height = 3.2e-3;
    p2.GroundPlaneLength = 0.25;
    p2.GroundPlaneWidth = 0.20;
    p2.Width = 0.099;
    p2.Length = 0.078;
    for fo = [20 30 36]
        p3 = p2;
        p3.FeedOffset = [fo * 1e-3 0];
        z = impedance(p3, 865e6);
        fprintf('  h=3.2 feed=%2.0f mm: Z=%6.1f %+7.1fj\n', fo, real(z), imag(z));
    end

    fprintf('\n--- narrower patch, h=1.6 ---\n');
    p4 = patchMicrostrip;
    p4.Substrate = d;
    p4.Height = 1.6e-3;
    p4.GroundPlaneLength = 0.25;
    p4.GroundPlaneWidth = 0.20;
    p4.Width = 0.050;
    p4.Length = 0.082;
    p4.FeedOffset = [38e-3 0];
    z = impedance(p4, 865e6);
    fprintf('  W=50 mm: Z=%6.1f %+7.1fj\n', real(z), imag(z));
end
