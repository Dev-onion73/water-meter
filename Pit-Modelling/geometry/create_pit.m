% create_pit.m
% Builds one complete pit environment: structure, reinforcement, air cavity
% and surrounding soil.
%
%   scene = create_pit('R1')                 % soil S2
%   scene = create_pit('R2', 'S3')
%   scene = create_pit('R2', 'S2', struct('variant', 'R2-02'))

function scene = create_pit(pitId, soilId, opts)

    if nargin < 2
        soilId = 'S2';
    end
    if nargin < 3
        opts = struct();
    end

    cfg = pit_config(pitId, soilId, opts);

    opening = create_access_opening(cfg);

    comps = {};
    comps = [comps, create_floor(cfg)];
    comps = [comps, create_walls(cfg)];

    if strcmp(cfg.roof.type, 'assembly')
        roofComps = create_r2_roof(cfg);
    else
        roofComps = create_roof(cfg, opening);
    end
    comps = [comps, roofComps];

    comps = [comps, create_access_cover(cfg, opening)];
    comps = [comps, create_reinforcement(cfg, roofComps)];

    comps{end+1} = air_cavity(cfg);
    comps = [comps, create_soil_domain(cfg, comps)];

    scene = assemble_scene(cfg, comps);

    if isfield(opts, 'variant') && ~isempty(opts.variant)
        variant = cfg.roof.variant;
        if strncmp(variant, cfg.id, numel(cfg.id))
            name = sprintf('%s-%s', variant, cfg.soil.key);
        else
            name = sprintf('%s-%s-%s', cfg.id, variant, cfg.soil.key);
        end
    else
        name = sprintf('%s-%s', cfg.id, cfg.soil.key);
    end

    % Concrete moisture scenario is part of the case identity, otherwise a wet
    % run would overwrite the standard model files.
    if isfield(cfg, 'concrete_case') && ~strcmp(cfg.concrete_case, 'std')
        name = sprintf('%s-C%s', name, upper(cfg.concrete_case));
    end
    scene.case_name = name;
end

function c = air_cavity(cfg)

    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);
    D = cfg.cavity.internal(3);

    prov = make_provenance('project', 'high', 'verified', ...
        'Internal air region defined by the pit internal dimensions.');

    c = box_component([cfg.id '.AIR.CAVITY'], 'Internal air cavity', 'air', ...
        cfg.materials.air, [0, 0, 0], [L, W, D], 'void', prov);
end
