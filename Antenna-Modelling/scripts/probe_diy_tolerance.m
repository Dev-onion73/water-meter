% probe_diy_tolerance.m
% How much does the hand-built foam patch drift for realistic build errors?

function probe_diy_tolerance()

    cfg = project_config();
    f0 = cfg.f0;
    S = load(fullfile(cfg.paths.designs, 'A1-diy.mat'));
    base = S.info;

    freq = linspace(0.855e9, 0.875e9, 9);

    fprintf('base: L=%.2f mm, feed=%.2f mm, h=%.1f mm, er=%.3f\n\n', ...
        base.length * 1e3, base.feed * 1e3, base.thickness * 1e3, base.epsilon_r);

    cases = {
        'nominal',        base.length, base.thickness, base.epsilon_r
        'L +1 mm',        base.length + 1e-3, base.thickness, base.epsilon_r
        'L -1 mm',        base.length - 1e-3, base.thickness, base.epsilon_r
        'foam er 1.03',   base.length, base.thickness, 1.03
        'foam er 1.08',   base.length, base.thickness, 1.08
        'gap 12 mm',      base.length, 12e-3, base.epsilon_r
        'gap 8 mm',       base.length, 8e-3, base.epsilon_r
    };

    fprintf('%-14s %8s %8s %8s %8s\n', 'case', 'f_res', 'S11@865', 'R', 'X');
    for k = 1:size(cases, 1)
        p = build(base, cases{k, 2}, cases{k, 3}, cases{k, 4});
        s = sparameters(p, freq);
        s11 = 20 * log10(abs(squeeze(s.Parameters(1, 1, :))));
        [~, im] = min(s11);
        [~, i0] = min(abs(freq - f0));
        z = impedance(p, f0);
        fprintf('%-14s %8.1f %8.2f %8.1f %8.1f\n', cases{k, 1}, ...
            freq(im) / 1e6, s11(i0), real(z), imag(z));
    end
end

function p = build(base, L, h, er)

    p = patchMicrostrip;
    sub = dielectric('FR4');
    sub.EpsilonR = er;
    sub.LossTangent = 0.001;
    sub.Thickness = h;
    p.Substrate = sub;
    p.Height = h;
    p.GroundPlaneLength = base.ground(1);
    p.GroundPlaneWidth = base.ground(2);
    p.Width = base.width;
    p.Length = L;
    p.FeedOffset = [base.feed, 0];
    p.Conductor = metal('Copper');
end
