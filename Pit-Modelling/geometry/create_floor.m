% create_floor.m
% Floor slab under the cavity. Spans the full external footprint so the walls
% sit on it without overlap.

function comps = create_floor(cfg)

    tw = cfg.wall.thickness;
    tf = cfg.floor.thickness;
    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);

    origin = [-tw, -tw, -tf];
    size   = [L + 2*tw, W + 2*tw, tf];

    prov = make_provenance('assumption', 'low', 'provisional', ...
        sprintf('%g mm floor slab thickness is a project modelling default.', ...
                cfg.mm.floor.thickness_mm));

    comps = { box_component([cfg.id '.FLOOR'], 'Floor slab', 'floor', ...
        cfg.materials.concrete, origin, size, 'solid', prov) };
end
