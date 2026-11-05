% validate_geometry.m
% Runs every validation group and returns one verdict.
%
% A pit model is not complete because it looks right in a figure. It is
% complete when this function returns PASS.

function result = validate_geometry(scene, verbose)

    if nargin < 2
        verbose = true;
    end

    findings = [ ...
        validate_dimensions(scene), ...
        validate_volumes(scene), ...
        validate_intersections(scene), ...
        validate_material_regions(scene), ...
        validate_closed_mesh(scene) ];

    statuses = cellfun(@(f) f.status, findings, 'UniformOutput', false);

    result.findings = findings;
    result.n_pass = sum(strcmp(statuses, 'PASS'));
    result.n_warn = sum(strcmp(statuses, 'WARN'));
    result.n_fail = sum(strcmp(statuses, 'FAIL'));
    result.status  = 'PASS';

    if result.n_fail > 0
        result.status = 'FAIL';
    end

    if verbose
        fprintf('\n--- geometry validation: %s %s ---\n', ...
            scene.pit_id, scene.soil_id);

        for k = 1:numel(findings)
            fprintf('  %-4s %-26s %s\n', findings{k}.status, ...
                findings{k}.check, findings{k}.detail);
        end

        fprintf('  %d passed, %d warnings, %d failed -> %s\n', ...
            result.n_pass, result.n_warn, result.n_fail, result.status);
    end
end
