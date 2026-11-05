% export_simulation_data.m
% Material manifest and region map for a case. These are the files a later
% electromagnetic solver consumes; they contain no simulation results.

function paths = export_simulation_data(scene, cfg)

    if nargin < 2
        cfg = project_config();
    end

    if ~exist(cfg.paths.material_data, 'dir')
        mkdir(cfg.paths.material_data);
    end

    name = case_name(scene);

    paths.materials = fullfile(cfg.paths.material_data, [name '-materials.csv']);
    paths.regions   = fullfile(cfg.paths.material_data, [name '-regions.csv']);

    fid = fopen(paths.materials, 'w');
    fprintf(fid, ['key,name,construction,epsilon_r,conductivity_S_per_m,' ...
                  'relative_mu,frequency_hz,source,confidence,notes\n']);
    for k = 1:numel(scene.materials)
        m = scene.materials(k);
        fprintf(fid, '%s,%s,%s,%.6g,%.6g,%.6g,%.6g,%s,%s,%s\n', ...
            m.key, m.name, m.construction.spec, m.em.epsilon_r, ...
            m.em.conductivity, m.em.relative_mu, m.em.frequency, ...
            m.provenance.source, m.provenance.confidence, m.provenance.notes);
    end
    fclose(fid);

    fid = fopen(paths.regions, 'w');
    fprintf(fid, ['id,group,material,role,min_x_m,min_y_m,min_z_m,' ...
                  'max_x_m,max_y_m,max_z_m\n']);
    for k = 1:numel(scene.components)
        c = scene.components(k);
        hi = c.origin + c.size;
        fprintf(fid, '%s,%s,%s,%s,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n', ...
            c.id, c.group, c.material, c.role, ...
            c.origin(1), c.origin(2), c.origin(3), hi(1), hi(2), hi(3));
    end
    fclose(fid);
end
