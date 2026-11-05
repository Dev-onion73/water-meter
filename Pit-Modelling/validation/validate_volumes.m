% validate_volumes.m
% Volume checks. Two independent kinds:
%   1. each triangle mesh encloses the box volume it claims (mesh integrity)
%   2. the assembled concrete volume matches a formula derived from the
%      configuration alone (geometry integrity)

function findings = validate_volumes(scene)

    tolRel = project_config().tol.volume_rel;

    findings = {};

    findings{end+1} = check_cavity(scene, tolRel);
    findings{end+1} = check_component_meshes(scene, tolRel);
    findings{end+1} = check_concrete(scene, tolRel);
    findings{end+1} = check_steel(scene);
    findings{end+1} = check_assembly_parts(scene);
end

function f = check_cavity(scene, tolRel)

    cfg = scene.config;

    idx = find(strcmp({scene.components.group}, 'air'), 1);
    if isempty(idx)
        f = finding('cavity volume', 'FAIL', 'No air cavity component.');
        return;
    end

    v = mesh_volume(scene.components(idx).vertices, scene.components(idx).faces);
    expected = cfg.expect.cavity_volume;

    if relerr(v, expected) > tolRel
        f = finding('cavity volume', 'FAIL', sprintf( ...
            'actual %.12g m3, expected %.12g m3', v, expected));
    else
        f = finding('cavity volume', 'PASS', sprintf('%.12g m3', v));
    end
end

function f = check_component_meshes(scene, tolRel)

    bad = {};

    for k = 1:numel(scene.components)
        c = scene.components(k);
        v = mesh_volume(c.vertices, c.faces);
        if relerr(v, c.volume_m3) > tolRel
            bad{end+1} = sprintf('%s (%.12g vs %.12g)', c.id, v, c.volume_m3); %#ok<AGROW>
        end
    end

    if isempty(bad)
        f = finding('component mesh volumes', 'PASS', sprintf( ...
            '%d component meshes enclose their stated volume.', ...
            numel(scene.components)));
    else
        f = finding('component mesh volumes', 'FAIL', ...
            sprintf('%d mismatches: %s', numel(bad), strjoin(head(bad, 5), '; ')));
    end
end

function f = check_concrete(scene, tolRel)

    cfg = scene.config;

    idx = strcmp({scene.components.material}, cfg.materials.concrete);
    actual = sum([scene.components(idx).volume_m3]);

    expected = analytic_concrete_volume(cfg);

    if relerr(actual, expected) > tolRel
        f = finding('concrete volume', 'FAIL', sprintf( ...
            'geometry %.12g m3, formula %.12g m3', actual, expected));
    else
        f = finding('concrete volume', 'PASS', sprintf('%.12g m3', actual));
    end
end

function f = check_steel(scene)

    cfg = scene.config;

    idx = strcmp({scene.components.group}, 'rebar');
    bars = scene.components(idx);

    if isempty(bars)
        f = finding('reinforcement', 'WARN', 'No reinforcement generated.');
        return;
    end

    diameters = unique([cfg.reinforcement.roof.diameter, ...
                        cfg.reinforcement.wall.diameter, ...
                        cfg.reinforcement.floor.diameter]);

    tol = project_config().tol.length_abs;
    bad = {};
    total = 0;

    for k = 1:numel(bars)
        dims = sort(bars(k).size);
        total = total + bars(k).volume_m3;

        if abs(dims(1) - dims(2)) > tol
            bad{end+1} = sprintf('%s cross-section %s', bars(k).id, mat2str(dims)); %#ok<AGROW>
            continue;
        end
        if min(abs(dims(1) - diameters)) > tol
            bad{end+1} = sprintf('%s diameter %.6g', bars(k).id, dims(1)); %#ok<AGROW>
        end
    end

    if isempty(bad)
        f = finding('reinforcement', 'PASS', sprintf( ...
            '%d bars, cross-section %.0f mm, total steel %.6g m3.', ...
            numel(bars), diameters(1) * 1e3, total));
    else
        f = finding('reinforcement', 'FAIL', ...
            sprintf('%d bad bars: %s', numel(bad), strjoin(head(bad, 5), '; ')));
    end
end

function f = check_assembly_parts(scene)

    cfg = scene.config;

    if ~strcmp(cfg.roof.type, 'assembly')
        f = finding('roof assembly parts', 'PASS', 'Not applicable (RCC roof).');
        return;
    end

    tol = project_config().tol.length_abs;
    bad = {};

    variant = upper(cfg.roof.variant);
    if strcmp(variant, 'DEFAULT')
        variant = 'R2-04';
    end

    groups = {scene.components.group};
    lid = lid_region(cfg);

    if isempty(find(strcmp(groups, 'strip'), 1))
        bad{end+1} = 'concrete strip missing';
    end

    plateIdx = find(strcmp(groups, 'plate'));
    if strcmp(variant, 'R2-04')
        if isempty(plateIdx)
            bad{end+1} = 'metal plate missing';
        else
            expected = [lid.w, lid.h, cfg.roof.plate.thickness];
            if max(abs(scene.components(plateIdx(1)).size - expected)) > tol
                bad{end+1} = sprintf('plate size %s', ...
                    mat2str(scene.components(plateIdx(1)).size));
            end
        end
    elseif ~isempty(plateIdx)
        bad{end+1} = 'open-aperture variant must not contain a metal plate';
    end

    paverIdx = find(strcmp(groups, 'paver'));
    if isempty(paverIdx)
        bad{end+1} = 'paver layer missing';
    else
        % The open-aperture variant leaves the lid uncovered; the complete
        % assembly covers the entire top.
        fullArea = cfg.expect.external_x * cfg.expect.external_y;

        if strcmp(variant, 'R2-01')
            expectedVolume = (fullArea - lid.w * lid.h) * cfg.roof.paver.thickness;
        else
            expectedVolume = fullArea * cfg.roof.paver.thickness;
        end

        actual = sum([scene.components(paverIdx).volume_m3]);

        if abs(actual - expectedVolume) > 1e-9 * max(expectedVolume, eps)
            bad{end+1} = sprintf('paver volume %.6g vs %.6g', ...
                actual, expectedVolume);
        end

        origins = vertcat(scene.components(paverIdx).origin);
        sizes   = vertcat(scene.components(paverIdx).size);
        loXY = min(origins(:, 1:2), [], 1);
        hiXY = max(origins(:, 1:2) + sizes(:, 1:2), [], 1);

        expectedLo = [-cfg.wall.thickness, -cfg.wall.thickness];
        expectedHi = [cfg.cavity.internal(1) + cfg.wall.thickness, ...
                      cfg.cavity.internal(2) + cfg.wall.thickness];

        if max(abs(loXY - expectedLo)) > tol || max(abs(hiXY - expectedHi)) > tol
            bad{end+1} = 'paver layer does not cover the external top';
        end

        if strcmp(variant, 'R2-01')
            for k = paverIdx
                c = scene.components(k);
                ov = min(c.origin(1:2) + c.size(1:2), lid.hi) ...
                     - max(c.origin(1:2), lid.lo);
                if all(ov > tol)
                    bad{end+1} = sprintf('%s covers the open aperture', c.id);
                end
            end
        end
    end

    if isempty(bad)
        f = finding('roof assembly parts', 'PASS', ...
            sprintf('Variant %s matches its definition.', variant));
    else
        f = finding('roof assembly parts', 'FAIL', strjoin(bad, '; '));
    end
end

function lid = lid_region(cfg)

    sw = cfg.roof.strip.width;
    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);

    lid.lo = [sw, 0];
    lid.hi = [L, W];
    lid.w  = L - sw;
    lid.h  = W;
end

% ------------------------------------------------------------------- helpers

function v = mesh_volume(V, F)

    v = 0;
    for k = 1:size(F, 1)
        a = V(F(k, 1), :);
        b = V(F(k, 2), :);
        c = V(F(k, 3), :);
        v = v + dot(a, cross(b, c));
    end
    v = v / 6;
end

function r = relerr(actual, expected)

    scale = max(abs(expected), eps);
    r = abs(actual - expected) / scale;
end

function v = analytic_concrete_volume(cfg)

    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);
    tw = cfg.wall.thickness;
    tf = cfg.floor.thickness;
    H  = cfg.wall.height;

    v_floor = (L + 2*tw) * (W + 2*tw) * tf;
    v_walls = 2*tw*(W + 2*tw)*H + 2*L*tw*H;

    if strcmp(cfg.roof.type, 'rcc')
        tr = cfg.roof.thickness;
        openingArea = cfg.roof.opening.size(1) * cfg.roof.opening.size(2);
        roofArea = (L + 2*tw) * (W + 2*tw) - openingArea;
        v_roof = roofArea * tr;
    else
        % The concrete strip is part of the lid in every assembly variant.
        v_roof = cfg.roof.strip.width * W * cfg.roof.strip.thickness;
    end

    v = v_floor + v_walls + v_roof;
end

function out = head(cellArray, n)

    if numel(cellArray) <= n
        out = cellArray;
    else
        out = cellArray(1:n);
        out{end+1} = sprintf('... and %d more', numel(cellArray) - n);
    end
end
