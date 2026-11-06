% probe_loss_sweep.m
% Does tanD = 0 behave like a limit of small loss, or is it an edge case?

function probe_loss_sweep()

    cfg = project_config();
    f0 = cfg.f0;
    S = load(fullfile(cfg.paths.designs, 'A1.mat'));
    g = S.info;
    f = linspace(840e6, 890e6, 11);

    for td = [0 1e-6 0.026]
        sub = dielectric('FR4');
        sub.EpsilonR = g.epsilon_r;
        sub.Thickness = g.thickness;
        sub.LossTangent = td;

        p = patchMicrostrip;
        p.Substrate = sub;
        p.Height = g.thickness;
        p.GroundPlaneLength = 0.22;
        p.GroundPlaneWidth = 0.16;
        p.Width = g.width;
        p.Length = g.length;
        p.FeedOffset = [g.feed, 0];

        z = impedance(p, f0);
        s = sparameters(p, f);
        s11 = 20 * log10(abs(squeeze(s.Parameters(1, 1, :))));
        [mn, i] = min(s11);

        fprintf('tanD=%-6.4g Z=%7.1f %+8.1fj   min S11 %6.2f dB @ %5.1f MHz\n', ...
            td, real(z), imag(z), mn, f(i) / 1e6);
    end
end
