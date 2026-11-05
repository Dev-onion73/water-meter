% validate_material_regions.m
% Every component must resolve to a material with both a construction identity
% and an electromagnetic identity, and every value must carry provenance.

function findings = validate_material_regions(scene)

    keys = {scene.materials.key};

    missing = {};
    invalid = {};

    for k = 1:numel(scene.components)
        c = scene.components(k);
        if ~any(strcmp(keys, c.material))
            missing{end+1} = sprintf('%s -> "%s"', c.id, c.material); %#ok<AGROW>
        end
    end

    for k = 1:numel(scene.materials)
        m = scene.materials(k);

        if ~isfield(m, 'construction') || ~isfield(m.construction, 'spec') ...
                || isempty(m.construction.spec)
            invalid{end+1} = sprintf('%s: no construction identity', m.key); %#ok<AGROW>
            continue;
        end

        if ~isfield(m, 'em') || ...
                ~isfinite(m.em.epsilon_r) || m.em.epsilon_r < 1 || ...
                ~isfinite(m.em.conductivity) || m.em.conductivity < 0 || ...
                ~isfinite(m.em.relative_mu) || m.em.relative_mu <= 0
            invalid{end+1} = sprintf('%s: invalid EM values', m.key); %#ok<AGROW>
        end

        if ~isfield(m, 'provenance') || ...
                ~isfield(m.provenance, 'source') || ...
                ~isfield(m.provenance, 'confidence')
            invalid{end+1} = sprintf('%s: no provenance', m.key); %#ok<AGROW>
        end
    end

    findings = {};

    if isempty(missing)
        findings{end+1} = finding('component materials', 'PASS', ...
            sprintf('%d components resolve to %d materials.', ...
                    numel(scene.components), numel(scene.materials)));
    else
        findings{end+1} = finding('component materials', 'FAIL', ...
            sprintf('%d unresolved: %s', numel(missing), strjoin(missing, '; ')));
    end

    if isempty(invalid)
        findings{end+1} = finding('material database', 'PASS', ...
            'All materials carry construction, EM and provenance fields.');
    else
        findings{end+1} = finding('material database', 'FAIL', ...
            strjoin(invalid, '; '));
    end

    findings{end+1} = report_provisional(scene);
end

function f = report_provisional(scene)

    prov = {scene.components.provenance};
    statuses = cellfun(@(p) p.status, prov, 'UniformOutput', false);

    nUnresolved = sum(strcmp(statuses, 'unresolved'));
    nProvisional = sum(strcmp(statuses, 'provisional'));

    f = finding('provenance accounting', 'PASS', sprintf( ...
        '%d provisional and %d unresolved components, all reported.', ...
        nProvisional, nUnresolved));
end
