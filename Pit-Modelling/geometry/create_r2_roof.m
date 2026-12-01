% create_r2_roof.m
% R2 special roof assembly: concrete strip, metal access lid and paver ring.
%
% The concrete strip is part of the lid structure and is present in every
% variant. The paver layer is a ring in R2-01, a full slab in R2-04, and absent
% in R2-04-metal so the metal plate is exposed.
%
% Variants:
%   R2-01       open aperture - strip + paver ring, no metal plate
%   R2-04       complete      - strip + flush metal plate + full paver slab
%   R2-04-metal exposed lid   - strip + flush metal plate, no paver
%
% Components are kept separate so the concrete/steel/paver interfaces survive
% into the electromagnetic region map.

function comps = create_r2_roof(cfg)

    L  = cfg.cavity.internal(1);
    W  = cfg.cavity.internal(2);
    D  = cfg.cavity.internal(3);
    tw = cfg.wall.thickness;

    ts = cfg.roof.strip.thickness;
    sw = cfg.roof.strip.width;
    tp = cfg.roof.plate.thickness;
    tv = cfg.roof.paver.thickness;

    variant = upper(cfg.roof.variant);
    if strcmp(variant, 'DEFAULT')
        variant = 'R2-04';
    end
    if ~any(strcmp(variant, {'R2-01', 'R2-04', 'R2-04-METAL'}))
        error('create_r2_roof:variant', ...
            'Unsupported R2 roof variant "%s". Supported: R2-01, R2-04, R2-04-metal.', ...
            cfg.roof.variant);
    end

    % Metal access lid region in the internal frame: the full internal width,
    % beside the concrete strip.
    lid = struct('x0', sw, 'y0', 0, 'w', L - sw, 'h', W);

    stripProv = make_provenance('assumption', 'low', 'provisional', ...
        ['Concrete strip thickness is not specified in the roof definition; ' ...
         'the value matches the wall thickness.']);
    plateProv = make_provenance('unresolved', 'none', 'unresolved', ...
        ['6 mm nominal plate. Alloy, support arrangement, fastening and ' ...
         'anchoring are unresolved.']);
    paverProv = make_provenance('project', 'medium', 'provisional', ...
        ['60 mm pavers over the entire top. Bedding, bonding and joint fill ' ...
         'are unresolved and not represented.']);

    comps = {};

    % 1. Concrete strip: part of the lid, always present.
    comps{end+1} = box_component([cfg.id '.ROOF.STRIP'], ...
        'Concrete roof strip', 'strip', cfg.materials.concrete, ...
        [0, 0, D], [sw, W, ts], 'solid', stripProv);

    % 2. Metal access lid, flush with the strip top. Absent in R2-01.
    if any(strcmp(variant, {'R2-04', 'R2-04-METAL'}))
        comps{end+1} = box_component([cfg.id '.ROOF.PLATE'], ...
            'Metal access lid plate', 'plate', cfg.roof.plate.material, ...
            [lid.x0, lid.y0, D + ts - tp], [lid.w, lid.h, tp], ...
            'solid', plateProv);
    end

    % 3. Pavers: cut out only where the lid is genuinely open (R2-01). In the
    %    complete assembly they cover the whole top, lid included.
    if strcmp(variant, 'R2-01')
        comps = [comps, paver_ring(cfg, lid, D + ts, tv, tw, L, W, paverProv)];
    elseif strcmp(variant, 'R2-04')
        comps{end+1} = box_component([cfg.id '.ROOF.PAVERS'], ...
            'Paver layer', 'paver', cfg.roof.paver.material, ...
            [-tw, -tw, D + ts], [L + 2*tw, W + 2*tw, tv], 'solid', paverProv);
    end
end

function comps = paver_ring(cfg, lid, z0, tv, tw, L, W, prov)

    xmin = -tw;      xmax = L + tw;
    ymin = -tw;      ymax = W + tw;

    tol = 1e-12;
    comps = {};

    mk = @(tag, name, origin, size) box_component( ...
        [cfg.id '.ROOF.PAVERS.' tag], name, 'paver', ...
        cfg.roof.paver.material, origin, size, 'solid', prov);

    if (lid.y0 - ymin) > tol
        comps{end+1} = mk('S', 'Paver layer south', ...
            [xmin, ymin, z0], [xmax - xmin, lid.y0 - ymin, tv]);
    end

    if (ymax - (lid.y0 + lid.h)) > tol
        comps{end+1} = mk('N', 'Paver layer north', ...
            [xmin, lid.y0 + lid.h, z0], ...
            [xmax - xmin, ymax - (lid.y0 + lid.h), tv]);
    end

    if (lid.x0 - xmin) > tol
        comps{end+1} = mk('W', 'Paver layer west', ...
            [xmin, lid.y0, z0], [lid.x0 - xmin, lid.h, tv]);
    end

    if (xmax - (lid.x0 + lid.w)) > tol
        comps{end+1} = mk('E', 'Paver layer east', ...
            [lid.x0 + lid.w, lid.y0, z0], ...
            [xmax - (lid.x0 + lid.w), lid.h, tv]);
    end

    if isempty(comps)
        error('create_r2_roof:pavers', 'Paver ring has no area for %s.', cfg.id);
    end
end
