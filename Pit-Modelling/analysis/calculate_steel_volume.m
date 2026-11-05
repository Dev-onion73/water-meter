% calculate_steel_volume.m
% Total reinforcement volume, from bar geometry.

function v = calculate_steel_volume(scene)

    idx = strcmp({scene.components.group}, 'rebar');
    v = sum([scene.components(idx).volume_m3]);
end
