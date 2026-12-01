% pit_433_scene.m
% Shared scene construction for the Full-Pit-Run-433 433 MHz cases.
%
%   [scene, surfs, extra, spec, p, cfg, opening, airTop] = ...
%       pit_433_scene(pitId, variant, soilId, surroundConcrete, pitConcrete, ground_z)
%
% Used by both build_433_pit_catalog_mesh (mesh generation) and
% estimate_full_pit_433_cells (cell-count gate), so the estimate and the
% built mesh can never disagree about geometry.
%
% Rebar is omitted for Tier C, per the existing convention.

function [scene, surfs, extra, spec, p, cfg, opening, airTop] = ...
        pit_865_scene(pitId, variant, soilId, surroundConcrete, pitConcrete, ground_z, metalLid)

    if nargin < 7 || isempty(metalLid)
        metalLid = false;
    end

    opts = struct('variant', variant, ...
                  'surround_concrete', surroundConcrete, ...
                  'pit_concrete', pitConcrete, ...
                  'ground_z', ground_z, ...
                  'feed_offset', 0.02772, ...
                  'metal_lid', logical(metalLid), ...
                  'omit_rebar', true);

    cfg = pit_config(pitId, soilId, opts);
    opening = create_access_opening(cfg);
    D = cfg.cavity.internal(3);

    scene = create_pit(pitId, soilId, opts);

    if strcmp(cfg.roof.type, 'assembly')
        if strcmp(cfg.roof.variant, 'R2-01')
            airTop = D + cfg.roof.strip.thickness + cfg.roof.paver.thickness;
        else
            airTop = D + cfg.roof.strip.thickness - cfg.roof.plate.thickness;
        end
    else
        airTop = D + cfg.roof.thickness - cfg.cover.thickness;
    end

    if airTop > D + 1e-9
        prov = make_provenance('assumption', 'high', 'provisional', ...
            'Air volume through the access opening above the cavity ceiling.');
        air = box_component([cfg.id '.AIR.RECESS'], 'Access opening air', 'air', ...
            'air', [opening.x0, opening.y0, D], ...
            [opening.w, opening.h, airTop - D], 'void', prov);
        scene.components(end+1) = air;
        scene.bounds = scene_bounds(scene.components);
    end

    % The cover is smaller than the opening by the seating clearance. That
    % thin gap is real air and must be modelled, otherwise it appears as
    % unassigned volume (I1: 3 mm ring, ~1.44e-3 m3, above the audit limit).
    if cfg.cover.thickness > 0 && cfg.cover.clearance > 0
        prov = make_provenance('assumption', 'high', 'provisional', ...
            'Cover seating clearance ring around the access cover.');
        gap = box_component([cfg.id '.AIR.COVER_GAP'], 'Cover clearance air', ...
            'air', 'air', ...
            [opening.x0, opening.y0, airTop], ...
            [opening.w, opening.h, cfg.cover.thickness], 'void', prov);
        scene.components(end+1) = gap;
        scene.bounds = scene_bounds(scene.components);
    end

    spec = a1_865_spec(opts);
    [scene, surfs, extra] = insert_probe(scene, spec, opts);

    if opts.omit_rebar
        keep = true(1, numel(scene.components));
        for k = 1:numel(scene.components)
            if strncmp(scene.components(k).material, 'steel_Fe500D', 12)
                keep(k) = false;
            end
        end
        scene.components = scene.components(keep);
    end
    scene.bounds = scene_bounds(scene.components);

    p = probe_spec(spec, opts);
end
