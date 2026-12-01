% estimate_full_pit_433_cells.m
% Cell-count gate for the Full-Pit-Run-433 solve campaign.
%
%   est = estimate_full_pit_433_cells(pitId, variant, soilId, ...
%                                     surroundConcrete, pitConcrete, ground_z, res)
%
% Builds the same scene and voxel options as build_433_pit_catalog_mesh and
% returns the grid dimensions without writing any mesh. Used to prove a case
% fits the Palace memory budget before 738 meshes are rebuilt.
%
% est fields: cells, nx, ny, nz, cell, soil_cell, projected_peak_gb, ok
%
% The gate is a memory budget, not a cell count, because memory is what
% actually fails. LIMIT_GB is set below the 26 GB available so the analysis
% step and the rest of the machine still have headroom.

function est = estimate_full_pit_433_cells(pitId, variant, soilId, ...
                                           surroundConcrete, pitConcrete, ground_z, resIn)
    LIMIT_GB = 18;

    if nargin < 7 || isempty(resIn)
        res = pit_433_resolution(pitId);
    else
        res = pit_433_resolution(pitId, resIn);
    end

    [scene, ~, extra, spec] = ...
        pit_433_scene(pitId, variant, soilId, surroundConcrete, pitConcrete, ground_z);

    vox = pit_433_voxel_opts(spec, res, extra);
    vox.estimate_only = true;
    g = voxelise_scene(scene, vox);

    est.pit = pitId;
    est.variant = variant;
    est.soil = soilId;
    est.surround_concrete = surroundConcrete;
    est.pit_concrete = pitConcrete;
    est.ground_z = ground_z;
    est.cell = res.cell;
    est.soil_cell = res.soil_cell;
    est.nx = g.nx;  est.ny = g.ny;  est.nz = g.nz;
    est.cells = g.cells;
    est.projected_peak_gb = projected_peak_gb(est.cells);
    est.ok = est.projected_peak_gb <= LIMIT_GB;
end

function gb = projected_peak_gb(cells)
% Linear extrapolation from the measured S8 baseline: 12.7 GB peak at
% 506,863 cells with 4 MPI ranks. Deliberately crude - it is a gate, not a
% prediction, and it is only trusted above the measured point.
    gb = 12.7 * (cells / 506863);
end
