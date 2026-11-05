% create_reinforcement.m
% Provisional reinforcement geometry: floor, wall and roof bars as separate
% solids with their own material identity.
%
% The layout is the earlier project planning assumption. It has not been
% structurally checked and must never be read as a fabrication design. Roof
% bars are generated per roof strip so no bar crosses the access opening.

function comps = create_reinforcement(cfg, roofComps)

    comps = {};

    if ~cfg.reinforcement.enabled
        return;
    end

    prov = make_provenance('assumption', 'none', 'provisional', ...
        ['Provisional reinforcement layout from earlier project planning. ' ...
         'Not structurally checked; not a fabrication instruction.']);

    comps = [comps, floor_bars(cfg, prov)];
    comps = [comps, wall_bars(cfg, prov)];
    comps = [comps, roof_bars(cfg, roofComps, prov)];
end

% ---------------------------------------------------------------- floor bars

function comps = floor_bars(cfg, prov)

    comps = {};

    tw = cfg.wall.thickness;
    tf = cfg.floor.thickness;
    L  = cfg.cavity.internal(1);
    W  = cfg.cavity.internal(2);

    cover = cfg.reinforcement.cover;
    d     = cfg.reinforcement.floor.diameter;
    s     = cfg.reinforcement.floor.spacing;
    steel = cfg.materials.steel;

    xlo = -tw + cover + d/2;
    xhi = L + tw - cover - d/2;
    ylo = -tw + cover + d/2;
    yhi = W + tw - cover - d/2;
    z   = -tf + cover + d/2;

    if xhi <= xlo || yhi <= ylo
        return;
    end

    ypos = positions(ylo, yhi, s);
    xpos = positions(xlo, xhi, s);

    for k = 1:numel(ypos)
        lo = [xlo, ypos(k) - d/2, z - d/2];
        hi = [xhi, ypos(k) + d/2, z + d/2];
        comps{end+1} = bar([cfg.id '.REBAR.FLOOR.X'], k, lo, hi, steel, prov);
    end

    % The perpendicular layer sits one bar diameter above the first so the two
    % directions never occupy the same space at a crossing.
    for k = 1:numel(xpos)
        lo = [xpos(k) - d/2, ylo, z - d/2 + d];
        hi = [xpos(k) + d/2, yhi, z + d/2 + d];
        comps{end+1} = bar([cfg.id '.REBAR.FLOOR.Y'], k, lo, hi, steel, prov);
    end
end

% ----------------------------------------------------------------- wall bars

function comps = wall_bars(cfg, prov)

    comps = {};

    tw    = cfg.wall.thickness;
    cover = cfg.reinforcement.cover;
    d     = cfg.reinforcement.wall.diameter;
    s     = cfg.reinforcement.wall.spacing;
    steel = cfg.materials.steel;

    walls = create_walls(cfg);

    for w = 1:numel(walls)

        wall = walls{w};
        origin = wall.origin;
        sz     = wall.size;
        tag    = wall.id(strfind(wall.id, '.WALL.') + 6:end);

        thin = find(abs(sz - tw) < 1e-12, 1);

        if isempty(thin)
            error('create_reinforcement:wall', ...
                'Cannot identify the wall thickness axis for %s.', wall.id);
        end

        long = setdiff([1 2], thin);

        faces = face_positions(origin(thin), sz(thin), cover, d);
        inward = [1 -1];

        llo = origin(long) + cover + d/2;
        lhi = origin(long) + sz(long) - cover - d/2;

        zlo = cover + d/2;
        zhi = sz(3) - cover - d/2;

        if lhi <= llo || zhi <= zlo
            continue;
        end

        lpos = positions(llo, lhi, s);
        zpos = positions(zlo, zhi, s);

        for f = 1:numel(faces)
            faceTag = char('A' + f - 1);

            for k = 1:numel(lpos)
                lo = [0 0 0];
                hi = [0 0 0];

                lo(thin) = faces(f) - d/2;
                hi(thin) = faces(f) + d/2;
                lo(long) = lpos(k) - d/2;
                hi(long) = lpos(k) + d/2;
                lo(3) = zlo;
                hi(3) = zhi;

                comps{end+1} = bar( ...
                    sprintf('%s.REBAR.WALL.%s.V.%s', cfg.id, tag, faceTag), ...
                    k, lo, hi, steel, prov);
            end

            for k = 1:numel(zpos)
                lo = [0 0 0];
                hi = [0 0 0];

                % Horizontal bars sit one diameter inboard of the vertical bars
                % on the same face so the two directions do not intersect.
                hface = faces(f) + inward(f) * d;

                lo(thin) = hface - d/2;
                hi(thin) = hface + d/2;
                lo(long) = llo;
                hi(long) = lhi;
                lo(3) = zpos(k) - d/2;
                hi(3) = zpos(k) + d/2;

                comps{end+1} = bar( ...
                    sprintf('%s.REBAR.WALL.%s.H.%s', cfg.id, tag, faceTag), ...
                    k, lo, hi, steel, prov);
            end
        end
    end
end

% ----------------------------------------------------------------- roof bars

function comps = roof_bars(cfg, roofComps, prov)

    comps = {};

    if isempty(roofComps)
        return;
    end

    cover = cfg.reinforcement.cover;
    d     = cfg.reinforcement.roof.diameter;
    s     = cfg.reinforcement.roof.spacing;
    steel = cfg.materials.steel;

    switch lower(cfg.reinforcement.roof.layers)
        case 'both'
            layers = {'BOT', 'TOP'};
        case 'bottom'
            layers = {'BOT'};
        case 'top'
            layers = {'TOP'};
        otherwise
            error('create_reinforcement:layers', ...
                'Unsupported roof reinforcement layer option.');
    end

    for r = 1:numel(roofComps)

        comp = roofComps{r};

        if ~any(strcmp(comp.group, {'roof', 'strip'}))
            continue;
        end
        if ~strcmp(comp.material, cfg.materials.concrete)
            continue;
        end

        suffix = comp.id(numel(cfg.id) + 2:end);
        tag = upper(matlab.lang.makeValidName(suffix));

        o = comp.origin;
        sz = comp.size;

        xlo = o(1) + cover + d/2;
        xhi = o(1) + sz(1) - cover - d/2;
        ylo = o(2) + cover + d/2;
        yhi = o(2) + sz(2) - cover - d/2;

        if xhi <= xlo || yhi <= ylo
            continue;
        end

        xpos = positions(xlo, xhi, s);
        ypos = positions(ylo, yhi, s);

        for L = 1:numel(layers)

            if strcmp(layers{L}, 'BOT')
                z = o(3) + cover + d/2;
                yShift = d;
            else
                z = o(3) + sz(3) - cover - d/2;
                yShift = -d;
            end

            for k = 1:numel(ypos)
                lo = [xlo, ypos(k) - d/2, z - d/2];
                hi = [xhi, ypos(k) + d/2, z + d/2];
                comps{end+1} = bar(sprintf('%s.REBAR.ROOF.%s.%s.X', ...
                    cfg.id, tag, layers{L}), k, lo, hi, steel, prov);
            end

            for k = 1:numel(xpos)
                lo = [xpos(k) - d/2, ylo, z - d/2 + yShift];
                hi = [xpos(k) + d/2, yhi, z + d/2 + yShift];
                comps{end+1} = bar(sprintf('%s.REBAR.ROOF.%s.%s.Y', ...
                    cfg.id, tag, layers{L}), k, lo, hi, steel, prov);
            end
        end
    end
end

% ------------------------------------------------------------------- helpers

function c = bar(prefix, idx, lo, hi, steel, prov)

    c = box_component(sprintf('%s.%02d', prefix, idx), ...
        'Reinforcement bar', 'rebar', steel, lo, hi - lo, 'embedded', prov);
end

function p = positions(lo, hi, spacing)

    if hi <= lo
        p = [];
        return;
    end

    n = floor((hi - lo) / spacing + 1e-9);
    span = n * spacing;
    start = lo + (hi - lo - span) / 2;
    p = start + (0:n) * spacing;
end

function f = face_positions(origin, thickness, cover, d)

    f = [origin + cover + d/2, origin + thickness - cover - d/2];
    f = unique(f);
end
