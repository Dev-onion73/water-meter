% calculate_concrete_volume.m
% Total concrete volume in the scene, from component identities.

function v = calculate_concrete_volume(scene, materialKey)

    if nargin < 2
        materialKey = scene.config.materials.concrete;
    end

    idx = strcmp({scene.components.material}, materialKey);
    v = sum([scene.components(idx).volume_m3]);
end
