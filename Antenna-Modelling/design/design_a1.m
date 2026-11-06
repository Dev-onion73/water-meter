% design_a1.m
% Linearly polarised probe-fed patch on FR4 (or the ideal upper-bound variant).
%
% Width is chosen first and held: on 1.6 mm FR4 at 865 MHz a 50 mm width gives an
% edge resistance near 50 ohm, while the toolbox's design() default width (~99 mm)
% gives only a few ohms and cannot be matched with a probe. Because design()
% recomputes Width, the starting length is calculated analytically instead and
% then tuned.

function [ant, info] = design_a1(substrateKind, opts)

    if nargin < 1 || isempty(substrateKind)
        substrateKind = 'fr4';
    end
    if nargin < 2
        opts = struct();
    end

    cfg = project_config();
    sub = substrates(substrateKind, cfg);

    W = 0.050;
    if isfield(opts, 'width') && ~isempty(opts.width)
        W = opts.width;
    end
    L = microstrip_length(cfg.f0, sub.EpsilonR, sub.Thickness, W);

    p = patchMicrostrip;
    p.Substrate = sub;
    p.Height = sub.Thickness;
    p.GroundPlaneLength = 0.22;
    p.GroundPlaneWidth = 0.16;
    p.Width = W;
    p.Length = L;
    p.FeedOffset = [0.30 * L, 0];

    if isfield(opts, 'conductor') && ~isempty(opts.conductor)
        p.Conductor = metal(opts.conductor);
        fprintf('  conductor: %s\n', opts.conductor);
    end

    if isfield(opts, 'ground') && ~isempty(opts.ground)
        p.GroundPlaneLength = opts.ground(1);
        p.GroundPlaneWidth = opts.ground(2);
    end

    fprintf('  A1/%s analytic start: L=%.2f mm W=%.2f mm feed=%.2f mm\n', ...
        substrateKind, L * 1e3, W * 1e3, 0.30 * L * 1e3);

    if isfield(opts, 'fixed_geometry') && ~isempty(opts.fixed_geometry)
        % Material-comparison runs hold the geometry of the tuned FR4 design,
        % so any change in the result comes from the dielectric alone.
        g = opts.fixed_geometry;
        p.Length = g.length;
        p.Width = g.width;
        p.FeedOffset = [g.feed, 0];
        L = g.length;
        W = g.width;
        ant = p;
        table = struct([]);
        fprintf('  fixed geometry: L=%.2f mm W=%.2f mm feed=%.2f mm\n', ...
            L * 1e3, W * 1e3, g.feed * 1e3);
    else
        [ant, table] = tune_patch(p, cfg.f0, opts);
    end

    info.id = 'A1';
    info.label = 'Linearly polarised patch';
    info.substrate = substrateKind;
    info.epsilon_r = sub.EpsilonR;
    info.loss_tangent = sub.LossTangent;
    info.thickness = sub.Thickness;
    info.length = ant.Length;
    info.width = ant.Width;
    info.feed = ant.FeedOffset(1);
    info.ground = [ant.GroundPlaneLength, ant.GroundPlaneWidth];
    info.tuning = table;
    info.notes = ['Probe-fed rectangular patch, 50 mm wide, on a 220 x 160 mm ' ...
        'ground plane. Width held fixed because it sets the edge resistance.'];
end

% Hammerstad-style estimate of the resonant length for a microstrip patch.
function L = microstrip_length(f0, er, h, W)

    c0 = 299792458;

    ereff = (er + 1) / 2 + (er - 1) / 2 / sqrt(1 + 12 * h / W);
    dL = 0.412 * h * ((ereff + 0.3) * (W / h + 0.264)) / ...
        ((ereff - 0.258) * (W / h + 0.8));

    L = c0 / (2 * f0 * sqrt(ereff)) - 2 * dL;
end
