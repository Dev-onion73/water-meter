% calculate_cavity_volume.m
% Internal air volume as represented by the cavity component.

function v = calculate_cavity_volume(scene)

    idx = find(strcmp({scene.components.group}, 'air'), 1);

    if isempty(idx)
        v = 0;
        return;
    end

    v = scene.components(idx).volume_m3;
end
