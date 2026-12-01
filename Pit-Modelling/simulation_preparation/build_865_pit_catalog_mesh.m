function ok = build_865_pit_catalog_mesh(pitId, variant, soilId, ...
                                     surroundConcrete, pitConcrete, ground_z, outDir, resIn, metalLid)
% Mesh-only Tier C builder for Full-Pit-Run-865.
% No .mat, config, run or simulation output is written.
%
%   build_865_pit_catalog_mesh(..., outDir)
%   build_865_pit_catalog_mesh(..., outDir, res)
%   build_865_pit_catalog_mesh(..., outDir, res, metalLid)
%
% Without `resIn`, pit_433_resolution decides the voxel resolution.
% `metalLid = true` replaces the concrete cover with a 6 mm steel plate and,
% for R2, exposes the existing metal plate by removing the paver layer.

    if nargin < 9 || isempty(metalLid)
        metalLid = false;
    end

    if nargin == 7 || (nargin >= 8 && isempty(resIn))
        res = pit_433_resolution(pitId);
    elseif nargin >= 8
        res = pit_433_resolution(pitId, resIn);
    else
        error('build_865_pit_catalog_mesh:inputs', ...
              'Need pitId,variant,soilId,surroundConcrete,pitConcrete,ground_z,outDir[,res,metalLid]');
    end

    [scene, surfs, extra, spec, p, cfg, opening, airTop] = ...
        pit_865_scene(pitId, variant, soilId, surroundConcrete, pitConcrete, ground_z, metalLid);

    vox = pit_433_voxel_opts(spec, res, extra);
    grid = voxelise_scene(scene, vox);

    if ~exist(fullfile(outDir, 'meshes'), 'dir'), mkdir(fullfile(outDir, 'meshes')); end
    if ~exist(fullfile(outDir, 'audits'), 'dir'), mkdir(fullfile(outDir, 'audits')); end

    suffix = '';
    if metalLid
        suffix = '_metal';
    end
    if strcmpi(soilId, 'C1')
        stem = sprintf('%s_c1_ext-%s_pit-%s_a1-865_z%04d%s_tierC', ...
            lower(pitId), lower(surroundConcrete), lower(pitConcrete), ...
            round(ground_z*1000), suffix);
    else
        stem = sprintf('%s_%s_pit-%s_a1-865_z%04d%s_tierC', ...
            lower(pitId), lower(soilId), lower(pitConcrete), ...
            round(ground_z*1000), suffix);
    end
    meshPath = fullfile(outDir, 'meshes', [stem '.msh']);
    auditPath = fullfile(outDir, 'audits', [stem '.audit.txt']);

    export_palace_mesh(grid, meshPath, struct('surfaces', surfs));
    ok = audit_433_pit_mesh(meshPath, auditPath, grid, surfs, spec, p, ...
                            scene, cfg, opening, airTop, pitId, variant, ...
                            soilId, surroundConcrete, pitConcrete, res, '865');
end
