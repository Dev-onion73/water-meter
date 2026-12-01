function ok = audit_433_pit_mesh(meshPath, auditPath, grid, surfs, spec, p, ...
                                 scene, cfg, opening, airTop, pitId, variant, ...
                                 soilId, surroundConcrete, pitConcrete, res, band)
% Audit one Full-Pit-Run-433 mesh. No simulation data is used.
%
% `res` is optional; when given it is recorded so every mesh carries its own
% voxel-resolution provenance.

    if nargin < 16 || isempty(res)
        res = struct('cell', NaN, 'soil_cell', NaN);
    end
    if nargin < 17 || isempty(band)
        band = '433';
    end

    ok = true;
    notes = {};

    % ---------------- material database checks ----------------
    soilColors = find(strcmp({scene.materials.key}, cfg.soil_key), 1);
    if isempty(soilColors)
        ok = false; notes{end+1} = ['missing soil material ' cfg.soil_key];
    else
        sm = scene.materials(soilColors).em;
        if abs(sm.epsilon_r - cfg.soil.em.epsilon_r) > 1e-9 || ...
           abs(sm.conductivity - cfg.soil.em.conductivity) > 1e-12
            ok = false; notes{end+1} = 'soil material does not match cfg.soil';
        end
    end

    concKey = cfg.materials.concrete;
    cidx = find(strcmp({scene.materials.key}, concKey), 1);
    if isempty(cidx)
        ok = false; notes{end+1} = ['missing pit concrete ' concKey];
    else
        cm = scene.materials(cidx).em;
        mdb = cfg.material_db;
        midx = find(strcmp({mdb.key}, concKey), 1);
        if ~isempty(midx)
            em = mdb(midx).em;
            if abs(cm.epsilon_r - em.epsilon_r) > 1e-9 || ...
               abs(cm.conductivity - em.conductivity) > 1e-12
                ok = false; notes{end+1} = 'pit concrete does not match selected pit case';
            end
        end
    end

    % C1: explicitly report both values; they need not be equal.
    if strcmpi(soilId, 'C1')
        notes{end+1} = sprintf('C1 surround=%s pit=%s', ...
            surroundConcrete, pitConcrete);
        if strcmpi(surroundConcrete, pitConcrete)
            notes{end+1} = 'external and pit concrete cases are equal by selection';
        end
    end

    % ---------------- volume audit ----------------
    if ~all(grid.pass)
        ok = false; notes{end+1} = 'material volume audit failed';
    end
    if grid.unassigned_m3 > 1e-3
        ok = false; notes{end+1} = 'unassigned volume above 1e-3 m3';
    end

    % ---------------- pit environment ----------------
    names = {scene.components.name};
    isR2 = strcmp(cfg.roof.type, 'assembly');
    if isR2
        if ~any(strcmp(names, 'Concrete roof strip'))
            ok = false; notes{end+1} = 'missing R2 concrete roof strip';
        end
        if any(strcmpi(cfg.roof.variant, {'R2-04', 'R2-04-metal'})) && ~any(strcmp(names, 'Metal access lid plate'))
            ok = false; notes{end+1} = 'R2-04 missing metal lid plate';
        end
        if strcmpi(cfg.roof.variant, 'R2-01') && any(strcmp(names, 'Metal access lid plate'))
            ok = false; notes{end+1} = 'R2-01 unexpectedly has metal lid plate';
        end
    else
        if ~any(strcmp(names, 'Access cover'))
            ok = false; notes{end+1} = 'missing access cover';
        end
    end

    if airTop <= cfg.cavity.internal(3) + 1e-9
        ok = false; notes{end+1} = 'no air above cavity ceiling';
    end
    if opening.w <= 0 || opening.h <= 0
        ok = false; notes{end+1} = 'invalid access opening';
    end

    % ---------------- antenna surface checks ----------------
    tags = [surfs.tag];
    need = [101 102 105 107];
    for t = need
        if ~any(tags == t)
            ok = false; notes{end+1} = sprintf('missing antenna surface tag %d', t);
        end
    end

    for k = 1:numel(surfs)
        s = surfs(k);
        if s.tag == 101 && abs(s.coord - spec.ground_z) > 1e-9
            ok = false; notes{end+1} = 'ground surface z mismatch';
        end
        if s.tag == 102 && abs(s.coord - spec.patch_z) > 1e-9
            ok = false; notes{end+1} = 'patch surface z mismatch';
        end
        if s.tag == 105 && abs(s.coord - spec.ground_z) > 1e-9
            ok = false; notes{end+1} = 'port surface z mismatch';
        end
        if s.tag == 107
            if any(strcmp(s.axis, {'x','y'}))
                if any(abs(s.r2 - [spec.ground_z spec.patch_z]) > 1e-9)
                    ok = false; notes{end+1} = 'probe pin wall z mismatch';
                end
            elseif strcmp(s.axis, 'z')
                if abs(s.coord - spec.ground_z) > 1e-9
                    ok = false; notes{end+1} = 'probe pin bottom z mismatch';
                end
            end
        end
    end

    % ---------------- antenna fit ----------------
    L = cfg.cavity.internal(1); W = cfg.cavity.internal(2);
    D = cfg.cavity.internal(3);
    gx0 = spec.centre(1) - spec.ground(1)/2;
    gx1 = spec.centre(1) + spec.ground(1)/2;
    gy0 = spec.centre(2) - spec.ground(2)/2;
    gy1 = spec.centre(2) + spec.ground(2)/2;
    px0 = spec.centre(1) - spec.patch(1)/2;
    px1 = spec.centre(1) + spec.patch(1)/2;
    py0 = spec.centre(2) - spec.patch(2)/2;
    py1 = spec.centre(2) + spec.patch(2)/2;

    if gx0 < 0 || gy0 < 0 || gx1 > L || gy1 > W
        ok = false; notes{end+1} = 'ground outside cavity plan';
    end
    if spec.ground_z < 0 || spec.ground_z > D
        ok = false; notes{end+1} = 'ground outside cavity height';
    end
    if spec.patch_z > D + 1e-9
        ok = false; notes{end+1} = 'patch above cavity ceiling';
    end
    if spec.foam_thickness <= 0
        ok = false; notes{end+1} = 'invalid foam thickness';
    end
    if spec.patch_z - spec.ground_z < spec.foam_thickness - 1e-9
        ok = false; notes{end+1} = 'foam stack inconsistent';
    end

    % Patch and foam at the ceiling must fit the opening.
    if spec.patch_z > D - 1e-9
        if px0 < opening.x0 || px1 > opening.x0 + opening.w || ...
           py0 < opening.y0 || py1 > opening.y0 + opening.h
            ok = false; notes{end+1} = 'patch does not fit access opening at ceiling';
        end
    end

    if abs(spec.drive_x - (spec.centre(1) + spec.feed_offset)) > 1e-9 || ...
       abs(spec.drive_y - spec.centre(2)) > 1e-9
        ok = false; notes{end+1} = 'feed coordinate mismatch';
    end
    if spec.drive_x < px0 || spec.drive_x > px1
        ok = false; notes{end+1} = 'feed outside patch';
    end

    d = dir(meshPath);
    fid = fopen(auditPath, 'w');
    fprintf(fid, 'Full-Pit-Run-%s mesh audit\n', band);
    fprintf(fid, '============================\n\n');
    fprintf(fid, 'Mesh: %s\n', meshPath);
    fprintf(fid, 'Mesh size: %.1f MB\n', d.bytes/1e6);
    fprintf(fid, 'Pit: %s\nVariant: %s\nSoil: %s\n', ...
        pitId, variant, soilId);
    fprintf(fid, 'External concrete: %s\nPit concrete: %s\n', ...
        surroundConcrete, pitConcrete);
    fprintf(fid, 'Ground z: %.4f m\nPatch z: %.4f m\n', ...
        spec.ground_z, spec.patch_z);
    fprintf(fid, 'Feed: x %.5f m, y %.5f m\n', spec.drive_x, spec.drive_y);
    fprintf(fid, 'Cavity: %.3f x %.3f x %.3f m\n', L, W, D);
    fprintf(fid, 'Opening: x [%.3f %.3f], y [%.3f %.3f], airTop %.3f m\n', ...
        opening.x0, opening.x0+opening.w, opening.y0, opening.y0+opening.h, airTop);
    fprintf(fid, 'Cells: %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    if ~isnan(res.cell)
        fprintf(fid, 'Voxel resolution: cell %.1f mm, soil_cell %.1f mm\n', ...
            res.cell*1e3, res.soil_cell*1e3);
    end
    fprintf(fid, 'Unassigned: %.6f m3\n', grid.unassigned_m3);
    fprintf(fid, '\nMaterials:\n');
    for k = 1:numel(grid.keys)
        fprintf(fid, '  %-16s voxel %.6f  expected %.6f  pass %d\n', ...
            grid.keys{k}, grid.voxel_m3(k), grid.expected_m3(k), grid.pass(k));
    end
    fprintf(fid, '\nAntenna surfaces:\n');
    for k = 1:numel(surfs)
        s = surfs(k);
        fprintf(fid, '  tag %d %-18s %-10s coord %.4f\n', ...
            s.tag, s.name, s.axis, s.coord);
    end
    fprintf(fid, '\nNotes:\n');
    for k = 1:numel(notes), fprintf(fid, '  %s\n', notes{k}); end
    if ok
        fprintf(fid, '\nAUDIT: PASS\n');
    else
        fprintf(fid, '\nAUDIT: FAIL\n');
    end
    fclose(fid);
end
