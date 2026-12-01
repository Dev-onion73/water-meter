% pit_433_voxel_opts.m
% Voxeliser options for a Full-Pit-Run-433 case.
%
%   vox = pit_433_voxel_opts(spec, res, extra)
%
% Single definition so the mesh builder and the cell-count gate use identical
% options. The local antenna cap is what sets S11 fidelity, so it is pinned
% here and is deliberately independent of the bulk resolution `res`.

function vox = pit_433_voxel_opts(spec, res, extra)

    vox = struct();
    vox.cell = res.cell;
    vox.soil_cell = res.soil_cell;
    vox.extra_faces = extra;
    vox.omit_rebar = true;
    vox.verbose = false;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];
end
