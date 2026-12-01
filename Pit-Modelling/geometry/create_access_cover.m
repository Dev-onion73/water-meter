% create_access_cover.m
% Removable precast access cover, seated in the roof opening.
%
% The cover is sized from the opening by the configured seating clearance; it is
% never assumed to fill the whole roof. Pits whose access is the roof assembly
% itself return no cover.

function comps = create_access_cover(cfg, opening)

    comps = {};

    tc = cfg.cover.thickness;
    cl = cfg.cover.clearance;

    if tc <= 0 || cfg.cover.panels == 0
        return;
    end

    mat = cfg.materials.cover;
    if isfield(cfg.cover, 'material') && ~isempty(cfg.cover.material)
        mat = cfg.cover.material;
    end

    tr = cfg.roof.thickness;
    D  = cfg.cavity.internal(3);

    if tc > tr + 1e-12
        error('create_access_cover:thickness', ...
            'Cover thickness (%g m) exceeds roof thickness (%g m) for %s.', ...
            tc, tr, cfg.id);
    end

    w = opening.w - 2*cl;
    h = opening.h - 2*cl;
    if w <= 0 || h <= 0
        error('create_access_cover:size', ...
            'Seating clearance leaves no cover area for %s.', cfg.id);
    end

    if strcmpi(cfg.cover.position, 'flush')
        z1 = D + tr;
        z0 = z1 - tc;
    else
        error('create_access_cover:position', ...
            'Unsupported cover position "%s".', cfg.cover.position);
    end

    origin = [opening.x0 + cl, opening.y0 + cl, z0];
    size   = [w, h, tc];

    prov = make_provenance('assumption', 'low', 'provisional', ...
        sprintf(['%g mm precast cover with %g mm seating clearance. ' ...
                 'Lid frame and seating geometry are unresolved.'], ...
                cfg.mm.cover.thickness_mm, cfg.mm.cover.clearance_mm));

    comps{end+1} = box_component([cfg.id '.COVER'], 'Access cover', 'cover', ...
        mat, origin, size, 'solid', prov);
end
