% case_name.m
% Canonical output name for a scene. The roof variant is included only when it
% was requested explicitly, so the 12-case matrix stays R1-S1 ... I1-S3 and the
% R2 roof sweep gets its own distinct names.

function name = case_name(scene)

    if isfield(scene, 'case_name') && ~isempty(scene.case_name)
        name = scene.case_name;
        return;
    end

    name = sprintf('%s-%s', scene.pit_id, scene.soil_id);
end
