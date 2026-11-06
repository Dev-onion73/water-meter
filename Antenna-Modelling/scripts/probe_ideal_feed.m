% probe_ideal_feed.m
% Why does the lossless variant lose its match at the same feed point?

function probe_ideal_feed()

    cfg = project_config();
    f0 = cfg.f0;
    S = load(fullfile(cfg.paths.designs, 'A1.mat'));
    g = struct('length', S.info.length, 'width', S.info.width, 'feed', S.info.feed);

    % Lossy reference at the tuned geometry
    subL = substrates('fr4', cfg);
    zL = impedance(make_patch(subL, g), f0);
    fprintf('lossy   @865: Z = %6.1f %+7.1fj\n', real(zL), imag(zL));

    % Lossless at the same feed, then across feed positions
    subI = substrates('ideal', cfg);
    zI = impedance(make_patch(subI, g), f0);
    fprintf('lossless@865: Z = %6.1f %+7.1fj\n', real(zI), imag(zI));

    fprintf('\nlossless feed sweep:\n');
    for frac = [0.30 0.36 0.40 0.44 0.47]
        gg = g;
        gg.feed = frac * g.length;
        p = make_patch(subI, gg);
        z = impedance(p, f0);
        s = sparameters(p, f0);
        fprintf('  feed=%.2fL (%.2f mm): Z=%6.1f %+7.1fj  S11=%6.2f dB\n', ...
            frac, gg.feed * 1e3, real(z), imag(z), ...
            20 * log10(abs(s.Parameters(1, 1, 1))));
    end
end

function p = make_patch(sub, g)

    p = patchMicrostrip;
    p.Substrate = sub;
    p.Height = sub.Thickness;
    p.GroundPlaneLength = 0.22;
    p.GroundPlaneWidth = 0.16;
    p.Width = g.width;
    p.Length = g.length;
    p.FeedOffset = [g.feed, 0];
end
