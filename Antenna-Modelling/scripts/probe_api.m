% probe_api.m
% One-off probe of the Antenna Toolbox API before writing the S1 modules.
% Reports which calls work, their signatures and their units.

function probe_api()

    fprintf('\n--- monopole ---\n');
    m = monopole;
    fprintf('properties: %s\n', strjoin(properties(m), ', '));

    d = design(m, 865e6);
    fprintf('design: Height=%.2f mm Width=%.2f mm GP=%.1f x %.1f mm\n', ...
        d.Height * 1e3, d.Width * 1e3, ...
        d.GroundPlaneLength * 1e3, d.GroundPlaneWidth * 1e3);

    f = linspace(840e6, 890e6, 11);
    s = sparameters(d, f);
    fprintf('sparameters: class=%s size=%s\n', class(s), mat2str(size(s.Parameters)));
    s11 = 20 * log10(abs(squeeze(s.Parameters(1, 1, :))));
    fprintf('S11 @865: %.2f dB\n', interp1(s.Frequencies, s11, 865e6));
    fprintf('sparameters properties: %s\n', strjoin(properties(s), ', '));

    try
        v = vswr(d, 865e6);
        fprintf('vswr @865: %s\n', mat2str(v));
    catch err
        fprintf('vswr failed: %s\n', err.message);
    end

    try
        [eff, dir, g] = efficiency(d, 865e6);
        fprintf('efficiency: eff=%g dir=%g gain=%g\n', eff, dir, g);
    catch err
        fprintf('efficiency failed: %s\n', err.message);
    end

    try
        [pat, az, el] = pattern(d, 865e6);
        fprintf('pattern: size=%s az=%d el=%d\n', ...
            mat2str(size(pat)), numel(az), numel(el));
    catch err
        fprintf('pattern failed: %s\n', err.message);
    end

    try
        r = peakRadiation(d, 865e6);
        fprintf('peakRadiation: %g\n', r);
    catch err
        fprintf('peakRadiation failed: %s\n', err.message);
    end

    fprintf('\n--- substrate ---\n');
    try
        sub = dielectric('FR4');
        fprintf('FR4: er=%.2f tand=%.4f thickness=%.2f mm\n', ...
            sub.RelativePermittivity, sub.LossTangent, sub.Thickness * 1e3);
        fprintf('dielectric properties: %s\n', strjoin(properties(sub), ', '));
    catch err
        fprintf('dielectric failed: %s\n', err.message);
    end

    fprintf('\n--- patch ---\n');
    t0 = tic;
    try
        p = patchMicrostrip;
        p.Substrate = dielectric('FR4');
        p.Height = 1.6e-3;
        p.GroundPlaneLength = 0.25;
        p.GroundPlaneWidth = 0.20;
        pd = design(p, 865e6);
        fprintf('patch design in %.1f s: L=%.1f mm W=%.1f mm feed=%s\n', ...
            toc(t0), pd.Length * 1e3, pd.Width * 1e3, mat2str(pd.FeedOffset * 1e3));
        ps = sparameters(pd, 865e6);
        fprintf('patch S11 @865: %.2f dB\n', ...
            20 * log10(abs(ps.Parameters(1, 1, 1))));
    catch err
        fprintf('patch design failed: %s\n', err.message);
    end

    fprintf('\n--- process spawn ---\n');
    [st, out] = system('echo shell-ok');
    fprintf('system status=%d out=%s\n', st, strtrim(out));
end
