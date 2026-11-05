% validate_dimensions.m
% Checks that the assembled geometry reproduces the configured dimensions and
% that the construction components meet where they are supposed to.

function findings = validate_dimensions(scene)

    cfg = scene.config;
    tol = cfg_tol();
    findings = {};

    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);
    D = cfg.cavity.internal(3);

    expectedMin = cfg.expect.structure_min;
    expectedMax = cfg.expect.structure_max;

    findings{end+1} = compare_vec('external envelope min', ...
        scene.bounds.structure.min, expectedMin, tol);
    findings{end+1} = compare_vec('external envelope max', ...
        scene.bounds.structure.max, expectedMax, tol);
    findings{end+1} = compare_vec('internal cavity bounds min', ...
        scene.bounds.cavity.min, [0 0 0], tol);
    findings{end+1} = compare_vec('internal cavity bounds max', ...
        scene.bounds.cavity.max, [L W D], tol);

    findings{end+1} = compare_scalar('internal length', ...
        scene.bounds.cavity.size(1), L, tol);
    findings{end+1} = compare_scalar('internal width', ...
        scene.bounds.cavity.size(2), W, tol);
    findings{end+1} = compare_scalar('internal depth', ...
        scene.bounds.cavity.size(3), D, tol);

    findings{end+1} = check_cover(scene);

    findings{end+1} = check_interfaces(scene);
end

function f = check_cover(scene)

    cfg = scene.config;

    if cfg.cover.thickness <= 0
        f = finding('cover', 'PASS', 'Pit has no separate access cover (by configuration).');
        return;
    end

    idx = find(strcmp({scene.components.group}, 'cover'), 1);
    if isempty(idx)
        f = finding('cover', 'FAIL', 'Configured cover component was not generated.');
        return;
    end

    c = scene.components(idx);
    o = cfg.roof.opening;
    cl = cfg.cover.clearance;

    expectedSize = [o.size(1) - 2*cl, o.size(2) - 2*cl, cfg.cover.thickness];
    expectedO    = [o.offset(1) + cl, o.offset(2) + cl];

    tol = cfg_tol();

    if max(abs(c.size - expectedSize)) > tol
        f = finding('cover', 'FAIL', sprintf( ...
            'Cover size %s does not match opening minus clearance %s.', ...
            mat2str(c.size), mat2str(expectedSize)));
        return;
    end

    if max(abs(c.origin(1:2) - expectedO)) > tol
        f = finding('cover', 'FAIL', 'Cover is not centred in the access opening.');
        return;
    end

    f = finding('cover', 'PASS', 'Cover footprint and seating match the opening.');
end

function f = check_interfaces(scene)

    tol = cfg_tol();
    cfg = scene.config;

    comps = scene.components;
    names = {comps.group};

    floorIdx = find(strcmp(names, 'floor'), 1);
    if isempty(floorIdx)
        f = finding('construction interfaces', 'FAIL', 'No floor component.');
        return;
    end

    floor = comps(floorIdx);
    floorTop = floor.origin(3) + floor.size(3);

    wallIdx = find(strcmp(names, 'wall'));

    if abs(floorTop) > tol
        f = finding('construction interfaces', 'FAIL', ...
            'Floor top face is not at z = 0.');
        return;
    end

    for k = wallIdx
        w = comps(k);
        if abs(w.origin(3) - floorTop) > tol
            f = finding('construction interfaces', 'FAIL', ...
                sprintf('%s does not sit on the floor.', w.id));
            return;
        end
        if abs((w.origin(3) + w.size(3)) - cfg.wall.height) > tol
            f = finding('construction interfaces', 'FAIL', ...
                sprintf('%s does not reach the roof level (%.0f mm).', ...
                        w.id, cfg.wall.height * 1e3));
            return;
        end
    end

    f = finding('construction interfaces', 'PASS', ...
        'Floor, walls and roof level meet at the configured z positions.');
end

function f = compare_vec(name, actual, expected, tol)

    if numel(actual) ~= numel(expected) || max(abs(actual - expected)) > tol
        f = finding(name, 'FAIL', sprintf('actual %s, expected %s', ...
            mat2str(actual, 8), mat2str(expected, 8)));
    else
        f = finding(name, 'PASS', mat2str(actual, 8));
    end
end

function f = compare_scalar(name, actual, expected, tol)

    if abs(actual - expected) > tol
        f = finding(name, 'FAIL', sprintf('actual %.9g, expected %.9g', ...
            actual, expected));
    else
        f = finding(name, 'PASS', sprintf('%.9g m', actual));
    end
end

function tol = cfg_tol()
    cfg = project_config();
    tol = cfg.tol.length_abs;
end
