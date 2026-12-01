% pit_433_resolution.m
% Voxel resolution ladder for the Full-Pit-Run-433 solve campaign.
%
%   res = pit_433_resolution(pitId)
%   res = pit_433_resolution(pitId, override)
%
% Why a ladder: peak Palace memory scales with element count. Measured
% baseline is 12.7 GB peak for 506,863 cells at np 4. The pre-coarsening
% meshes were 0.87-1.45 M cells, i.e. 22-36 GB projected, which does not fit
% a 30 GB machine (26 GB available). These values keep every case under
% 18 GB projected.
%
% The 40 mm pits reuse the resolution the S8 433 pit sweep proved converges
% (GMRES 862-1458 iterations). I1's 1.5 m cavity needs 70 mm to reach the
% budget; that is lambda/10 in air at 433 MHz (lambda = 692 mm), the usual
% first-order rule of thumb, so it is coarse but not unreasonable.
%
% The antenna region is NOT affected: voxelise_scene keeps the local cap
% (5 mm x/y, 2.5 mm z) and every component face is a forced grid plane.

function res = pit_433_resolution(pitId, override)

    if nargin >= 2 && ~isempty(override)
        res = override;
        if ~isfield(res, 'cell') || ~isfield(res, 'soil_cell')
            error('pit_433_resolution:override', ...
                'override needs both cell and soil_cell.');
        end
        return;
    end

    if strncmpi(pitId, 'I1', 2)
        res.cell = 0.070;
        res.soil_cell = 0.140;
    else
        res.cell = 0.040;
        res.soil_cell = 0.080;
    end
end
