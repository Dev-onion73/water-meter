% probe_api2.m
% Second probe: dielectric properties, patch resonance, AR and pattern options.

function probe_api2()

    fprintf('\n--- dielectric ---\n');
    d = dielectric('FR4');
    fprintf('class: %s\n', class(d));
    fprintf('properties: %s\n', strjoin(properties(d), ', '));
    disp(d);

    fprintf('\n--- patch resonance ---\n');
    p = patchMicrostrip;
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.GroundPlaneLength = 0.25;
    p.GroundPlaneWidth = 0.20;
    pd = design(p, 865e6);
    fprintf('L=%.1f W=%.1f feed=%s height=%.2f mm\n', ...
        pd.Length * 1e3, pd.Width * 1e3, mat2str(pd.FeedOffset * 1e3), ...
        pd.Height * 1e3);

    f = linspace(700e6, 1000e6, 61);
    s = sparameters(pd, f);
    s11 = 20 * log10(abs(squeeze(s.Parameters(1, 1, :))));
    [mn, imn] = min(s11);
    fprintf('patch min S11 %.2f dB at %.1f MHz\n', mn, f(imn) / 1e6);

    fprintf('\n--- efficiency forms ---\n');
    e1 = efficiency(pd, 865e6);
    fprintf('efficiency single output: %g\n', e1);

    fprintf('\n--- analytic vs numerical ---\n');
    try
        e2 = efficiency(pd, 865e6);
        r = resonantFrequency(pd);
        fprintf('resonantFrequency: %.2f MHz\n', r / 1e6);
    catch err
        fprintf('resonantFrequency failed: %s\n', err.message);
    end

    fprintf('\n--- axial ratio availability ---\n');
    fprintf('exist axialRatio: %d\n', exist('axialRatio', 'file'));
    try
        ar = axialRatio(pd, 865e6, 0, 90);
        fprintf('axialRatio: %g\n', ar);
    catch err
        fprintf('axialRatio failed: %s\n', err.message);
    end

    fprintf('\n--- pattern polarisation options ---\n');
    try
        [rhcp] = pattern(pd, 865e6, 0, 90, 'Polarization', 'RHCP');
        fprintf('RHCP pattern: size=%s value=%g\n', mat2str(size(rhcp)), rhcp);
    catch err
        fprintf('RHCP failed: %s\n', err.message);
    end

    fprintf('\n--- patternAzimuth signature ---\n');
    try
        [pa, az] = patternAzimuth(pd, 865e6, 0);
        fprintf('patternAzimuth: pat=%s az=%d\n', mat2str(size(pa)), numel(az));
    catch err
        fprintf('patternAzimuth failed: %s\n', err.message);
    end

    fprintf('\n--- peakRadiation output ---\n');
    pr = peakRadiation(pd, 865e6);
    fprintf('peakRadiation: %g\n', pr);
end
