% create_walls.m
% Four independent wall slabs around the internal cavity.
%
% The west and east walls span the full external width, so the north and south
% walls run only between them. That keeps the four solids non-overlapping and
% makes the wall-to-wall interfaces explicit at the corners.

function comps = create_walls(cfg)

    tw = cfg.wall.thickness;
    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);
    H = cfg.wall.height;

    prov = make_provenance('assumption', 'low', 'provisional', ...
        sprintf('%g mm wall thickness is a project modelling default.', ...
                cfg.mm.wall.thickness_mm));

    mk = @(tag, name, origin, size) box_component( ...
        [cfg.id '.WALL.' tag], name, 'wall', cfg.materials.concrete, ...
        origin, size, 'solid', prov);

    comps = { ...
        mk('S', 'South wall', [0, -tw, 0],        [L, tw, H]), ...
        mk('N', 'North wall', [0, W, 0],          [L, tw, H]), ...
        mk('W', 'West wall',  [-tw, -tw, 0],      [tw, W + 2*tw, H]), ...
        mk('E', 'East wall',  [L, -tw, 0],        [tw, W + 2*tw, H]) };
end
