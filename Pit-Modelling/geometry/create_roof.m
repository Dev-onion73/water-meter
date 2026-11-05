% create_roof.m
% RCC roof slab with an access opening, built as four non-overlapping strips.
%
% Modelling the roof as strips rather than as a slab minus a hole keeps every
% component a closed cuboid: no non-manifold geometry, no boolean operations,
% and an exact interface around the opening.

function comps = create_roof(cfg, opening)

    tw = cfg.wall.thickness;
    tr = cfg.roof.thickness;
    L  = cfg.cavity.internal(1);
    W  = cfg.cavity.internal(2);
    D  = cfg.cavity.internal(3);

    xmin = -tw;      xmax = L + tw;
    ymin = -tw;      ymax = W + tw;
    z0   = D;

    prov = make_provenance('assumption', 'low', 'provisional', ...
        sprintf('%g mm roof slab thickness is a project modelling default.', ...
                cfg.mm.roof.thickness_mm));

    mk = @(tag, name, origin, size) box_component( ...
        [cfg.id '.ROOF.' tag], name, 'roof', cfg.materials.concrete, ...
        origin, size, 'solid', prov);

    comps = {};
    tol = 1e-12;

    if (opening.y0 - ymin) > tol
        comps{end+1} = mk('S', 'Roof strip south', ...
            [xmin, ymin, z0], [xmax - xmin, opening.y0 - ymin, tr]);
    end
    if (ymax - (opening.y0 + opening.h)) > tol
        comps{end+1} = mk('N', 'Roof strip north', ...
            [xmin, opening.y0 + opening.h, z0], ...
            [xmax - xmin, ymax - (opening.y0 + opening.h), tr]);
    end
    if (opening.x0 - xmin) > tol
        comps{end+1} = mk('W', 'Roof strip west', ...
            [xmin, opening.y0, z0], [opening.x0 - xmin, opening.h, tr]);
    end
    if (xmax - (opening.x0 + opening.w)) > tol
        comps{end+1} = mk('E', 'Roof strip east', ...
            [opening.x0 + opening.w, opening.y0, z0], ...
            [xmax - (opening.x0 + opening.w), opening.h, tr]);
    end

    if isempty(comps)
        error('create_roof:empty', 'Roof has no solid area for %s.', cfg.id);
    end
end
