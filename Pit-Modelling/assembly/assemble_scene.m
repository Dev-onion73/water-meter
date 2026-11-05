% assemble_scene.m
% Merges components into one scene record. Everything downstream - validation,
% plotting, export and reporting - reads the scene and nothing else.

function scene = assemble_scene(cfg, comps)

    if isempty(comps)
        error('assemble_scene:empty', 'No components to assemble.');
    end

    scene.pit_id     = cfg.id;
    scene.soil_id    = cfg.soil.key;
    scene.label      = cfg.label;
    scene.units      = 'm';
    scene.config     = cfg;
    scene.materials  = [cfg.material_db, cfg.soil];
    scene.components = [comps{:}];
    scene.bounds     = scene_bounds(scene.components);

    % Grade level is the top of the built structure; the soil domain stops
    % there rather than covering the lid with soil.
    scene.ground_z = scene.bounds.structure.max(3);
end
