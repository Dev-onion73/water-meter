% create_soil_domain.m
% Surrounding soil volume, built as non-overlapping slabs around the pit so the
% exterior interfaces stay explicit and no boolean subtraction is required.
%
% Domain extent is an adjustable parameter: the initial margins are modelling
% assumptions, and the final size must follow simulation-domain convergence
% checks rather than being fixed by this file.

function comps = create_soil_domain(cfg, pitComps)

    side   = cfg.soil_domain.side_margin;
    bottom = cfg.soil_domain.bottom_margin;
    top    = cfg.soil_domain.top_margin;

    [xmin, xmax, ymin, ymax, zmin, zmax] = pit_bounds(pitComps);

    xd0 = xmin - side;   xd1 = xmax + side;
    yd0 = ymin - side;   yd1 = ymax + side;
    zd0 = zmin - bottom;

    soil = cfg.soil.key;

    prov = make_provenance('assumption', 'low', 'provisional', ...
        ['Initial soil domain extent. Final size must follow ' ...
         'simulation-domain convergence checks.']);

    comps = {};

    comps{end+1} = box_component([cfg.id '.SOIL.BOTTOM'], ...
        'Soil below pit', 'soil', soil, ...
        [xd0, yd0, zd0], [xd1 - xd0, yd1 - yd0, zmin - zd0], ...
        'solid', prov);

    if zmax > zmin
        comps{end+1} = box_component([cfg.id '.SOIL.S'], ...
            'Soil south of pit', 'soil', soil, ...
            [xd0, yd0, zmin], [xd1 - xd0, ymin - yd0, zmax - zmin], ...
            'solid', prov);

        comps{end+1} = box_component([cfg.id '.SOIL.N'], ...
            'Soil north of pit', 'soil', soil, ...
            [xd0, ymax, zmin], [xd1 - xd0, yd1 - ymax, zmax - zmin], ...
            'solid', prov);

        comps{end+1} = box_component([cfg.id '.SOIL.W'], ...
            'Soil west of pit', 'soil', soil, ...
            [xd0, ymin, zmin], [xmin - xd0, ymax - ymin, zmax - zmin], ...
            'solid', prov);

        comps{end+1} = box_component([cfg.id '.SOIL.E'], ...
            'Soil east of pit', 'soil', soil, ...
            [xmax, ymin, zmin], [xd1 - xmax, ymax - ymin, zmax - zmin], ...
            'solid', prov);
    end

    if top > 0
        comps = [comps, top_ring(cfg, soil, prov, ...
            xd0, xd1, yd0, yd1, xmin, xmax, ymin, ymax, zmax, top)];
    end
end

function comps = top_ring(cfg, soil, prov, xd0, xd1, yd0, yd1, ...
                          xmin, xmax, ymin, ymax, z0, t)

    comps = {};
    tol = 1e-12;
    idx = 1;

    strips = {
        [xd0, yd0, z0], [xd1 - xd0, ymin - yd0, t]
        [xd0, ymax, z0], [xd1 - xd0, yd1 - ymax, t]
        [xd0, ymin, z0], [xmin - xd0, ymax - ymin, t]
        [xmax, ymin, z0], [xd1 - xmax, ymax - ymin, t]
    };

    for k = 1:size(strips, 1)
        origin = strips{k, 1};
        sz     = strips{k, 2};
        if all(sz > tol)
            comps{end+1} = box_component( ...
                sprintf('%s.SOIL.TOP.%02d', cfg.id, idx), ...
                'Soil above grade', 'soil', soil, origin, sz, 'solid', prov);
            idx = idx + 1;
        end
    end
end

function [xmin, xmax, ymin, ymax, zmin, zmax] = pit_bounds(comps)

    lo = inf(1, 3);
    hi = -inf(1, 3);

    for k = 1:numel(comps)
        c = comps{k};
        lo = min(lo, c.origin);
        hi = max(hi, c.origin + c.size);
    end

    xmin = lo(1);  ymin = lo(2);  zmin = lo(3);
    xmax = hi(1);  ymax = hi(2);  zmax = hi(3);
end
