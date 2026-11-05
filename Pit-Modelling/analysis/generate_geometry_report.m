% generate_geometry_report.m
% Writes the Markdown case report and the component manifest CSV.
%
% The report is deterministic: no timestamps, no random ordering, so two runs of
% the same configuration produce byte-identical files.

function outPaths = generate_geometry_report(scene, validation, cfg)

    if nargin < 3
        cfg = project_config();
    end

    name = case_name(scene);

    mdPath  = fullfile(cfg.paths.reports, [name '.md']);
    csvPath = fullfile(cfg.paths.reports, [name '-components.csv']);

    fid = fopen(mdPath, 'w');
    write_markdown(fid, scene, validation);
    fclose(fid);

    write_component_csv(csvPath, scene);

    outPaths.report = mdPath;
    outPaths.components = csvPath;
end

function write_markdown(fid, scene, validation)

    cfg = scene.config;

    fprintf(fid, '# %s - %s\n\n', case_name(scene), scene.label);
    fprintf(fid, 'Surround medium: **%s** (%s).\n\n', scene.soil_id, ...
        scene.config.soil.construction.spec);

    fprintf(fid, '## Configuration (mm)\n\n');
    fprintf(fid, '| Parameter | Value |\n|---|---|\n');
    fprintf(fid, '| Internal length | %.0f mm |\n', cfg.mm.cavity.internal_mm(1));
    fprintf(fid, '| Internal width | %.0f mm |\n', cfg.mm.cavity.internal_mm(2));
    fprintf(fid, '| Internal depth | %.0f mm |\n', cfg.mm.cavity.internal_mm(3));
    fprintf(fid, '| Wall thickness | %.0f mm |\n', cfg.mm.wall.thickness_mm);
    fprintf(fid, '| Floor thickness | %.0f mm |\n', cfg.mm.floor.thickness_mm);

    if strcmp(cfg.roof.type, 'rcc')
        fprintf(fid, '| Roof type | RCC slab |\n');
        fprintf(fid, '| Roof thickness | %.0f mm |\n', cfg.mm.roof.thickness_mm);
    else
        fprintf(fid, '| Roof type | Assembly, variant %s |\n', upper(cfg.roof.variant));
        fprintf(fid, '| Wall top level | %.0f mm above internal floor |\n', ...
            cfg.wall.height * 1e3);
        fprintf(fid, '| Concrete strip | %.0f x %.0f mm |\n', ...
            cfg.mm.roof.strip.width_mm, cfg.mm.cavity.internal_mm(2));
        fprintf(fid, '| Strip thickness | %.0f mm |\n', cfg.mm.roof.strip.thickness_mm);
        fprintf(fid, '| Metal plate | %.0f x %.0f x %.0f mm |\n', ...
            cfg.mm.roof.opening.size_mm(1), cfg.mm.roof.opening.size_mm(2), ...
            cfg.mm.roof.plate.thickness_mm);
        if strcmpi(cfg.roof.variant, 'R2-01')
            paverText = sprintf('%.0f mm, entire top except the open lid aperture', ...
                cfg.mm.roof.paver.thickness_mm);
        else
            paverText = sprintf('%.0f mm, entire top, no cutout', ...
                cfg.mm.roof.paver.thickness_mm);
        end
        fprintf(fid, '| Pavers | %s |\n', paverText);
    end

    fprintf(fid, '| Roof opening | %.0f x %.0f mm at (%.0f, %.0f) mm |\n', ...
        cfg.mm.roof.opening.size_mm(1), cfg.mm.roof.opening.size_mm(2), ...
        cfg.mm.roof.opening.offset_mm(1), cfg.mm.roof.opening.offset_mm(2));
    fprintf(fid, '| Cover thickness | %.0f mm |\n', cfg.mm.cover.thickness_mm);
    fprintf(fid, '| Reinforcement | %.0f mm @ %.0f mm, cover %.0f mm |\n', ...
        cfg.mm.reinforcement.wall.diameter_mm, cfg.mm.reinforcement.wall.spacing_mm, ...
        cfg.mm.reinforcement.cover_mm);
    fprintf(fid, '\n');

    fprintf(fid, '## Assembled geometry\n\n');
    fprintf(fid, '| Quantity | Value |\n|---|---|\n');
    fprintf(fid, '| Internal cavity volume | %.6g m3 |\n', calculate_cavity_volume(scene));
    fprintf(fid, '| Expected cavity volume | %.6g m3 |\n', cfg.expect.cavity_volume);
    fprintf(fid, '| External envelope | %s mm |\n', ...
        mat2str(round(scene.bounds.structure.size * 1e3)));
    fprintf(fid, '| Expected envelope | %s mm |\n', ...
        mat2str(round(cfg.expect.external_envelope * 1e3)));
    fprintf(fid, '| Concrete volume | %.6g m3 |\n', ...
        calculate_concrete_volume(scene, cfg.materials.concrete));
    fprintf(fid, '| Cover concrete volume | %.6g m3 |\n', ...
        calculate_concrete_volume(scene, cfg.materials.cover));
    fprintf(fid, '| Reinforcement volume | %.6g m3 |\n', calculate_steel_volume(scene));
    fprintf(fid, '| Components | %d |\n', numel(scene.components));
    fprintf(fid, '\n');

    fprintf(fid, '## Validation\n\n');
    fprintf(fid, 'Result: **%s** (%d passed, %d warnings, %d failed)\n\n', ...
        validation.status, validation.n_pass, validation.n_warn, validation.n_fail);
    fprintf(fid, '| Check | Status | Detail |\n|---|---|---|\n');

    for k = 1:numel(validation.findings)
        f = validation.findings{k};
        fprintf(fid, '| %s | %s | %s |\n', f.check, f.status, ...
            strrep(f.detail, '|', '/'));
    end
    fprintf(fid, '\n');

    fprintf(fid, '## Materials\n\n');
    fprintf(fid, '| Key | Name | eps_r | sigma (S/m) | mu_r | Source | Confidence |\n');
    fprintf(fid, '|---|---|---|---|---|---|---|\n');

    for k = 1:numel(scene.materials)
        m = scene.materials(k);
        fprintf(fid, '| %s | %s | %.4g | %.4g | %.4g | %s | %s |\n', ...
            m.key, m.name, m.em.epsilon_r, m.em.conductivity, ...
            m.em.relative_mu, m.provenance.source, m.provenance.confidence);
    end
    fprintf(fid, '\n');

    fprintf(fid, '## Provisional and unresolved items\n\n');

    for k = 1:numel(cfg.provenance)
        p = cfg.provenance(k);
        if any(strcmp(p.status, {'provisional', 'unresolved'}))
            fprintf(fid, '- **%s** (%s, confidence %s): %s\n', ...
                p.field, p.status, p.confidence, p.notes);
        end
    end

    unresolvedIds = {};
    for k = 1:numel(scene.components)
        if strcmp(scene.components(k).provenance.status, 'unresolved')
            unresolvedIds{end+1} = scene.components(k).id; %#ok<AGROW>
        end
    end

    if ~isempty(unresolvedIds)
        fprintf(fid, '\nComponents carrying unresolved assumptions:\n\n');
        fprintf(fid, '%s\n', strjoin(unresolvedIds, ', '));
    end

    fprintf(fid, '\n## Modelling limits\n\n');
    fprintf(fid, '- No PDE Toolbox is installed: only base-MATLAB surface geometry was generated.\n');
    fprintf(fid, '- Tetrahedral/volume meshing is blocked and not claimed anywhere in this case.\n');
    fprintf(fid, '- Reinforcement is a provisional layout. It is not structurally checked and is not a fabrication design.\n');
    fprintf(fid, '- Material electromagnetic values are earlier project estimates, not measurements.\n');
    fprintf(fid, '- Construction dimensions and assemblies are research archetypes, not buildable specifications.\n');
end

function write_component_csv(path, scene)

    fid = fopen(path, 'w');
    fprintf(fid, ['id,name,group,material,role,origin_x_m,origin_y_m,origin_z_m,' ...
                  'size_x_m,size_y_m,size_z_m,volume_m3,triangles,provenance_status\n']);

    for k = 1:numel(scene.components)
        c = scene.components(k);
        fprintf(fid, '%s,%s,%s,%s,%s,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%d,%s\n', ...
            c.id, c.name, c.group, c.material, c.role, ...
            c.origin(1), c.origin(2), c.origin(3), ...
            c.size(1), c.size(2), c.size(3), ...
            c.volume_m3, size(c.faces, 1), c.provenance.status);
    end

    fclose(fid);
end
