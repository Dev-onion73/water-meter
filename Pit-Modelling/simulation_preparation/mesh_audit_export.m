% mesh_audit_export.m
% Export the EXACT voxel grid that Palace will solve, for visual inspection.
%
%   out = mesh_audit_export('R2','S2', opts)
%
% This does not draw a schematic. It runs the same voxelise_scene the Palace
% case builder runs, and writes:
%
%   <out>/mesh_audit.json   grid planes, material keys, occupancy, counts
%   <out>/mesh_slices.bin   the uint8 idx array, raw, for the viewer
%   <out>/surfaces.json     the internal PEC / SurfaceCurrent / flux sheets
%   <out>/audit.txt         human-readable summary
%
% Options:
%   out         output directory (default Test-Runs/MESH-AUDIT/<pit>-<soil>)
%   cell        volume cell size, m (default 0.015)
%   soil_cell   soil cell size, m (default 0.030)
%   antenna     'a1diy' | 'dipole' | 'none' (default 'dipole')
%   freq        driven frequency, GHz (default 0.865)
%
% The point is that the geometry under review and the geometry Palace solves
% come from one call to voxelise_scene, so they cannot disagree.

function out = mesh_audit_export(pitId, soilId, opts)

    if nargin < 1 || isempty(pitId),  pitId  = 'R2'; end
    if nargin < 2 || isempty(soilId), soilId = 'S2'; end
    if nargin < 3 || isempty(opts),   opts   = struct(); end

    root = fileparts(fileparts(mfilename('fullpath')));   % Pit-Modelling
    addpath(fullfile(root, 'configuration'));
    addpath(fullfile(root, 'geometry'));
    addpath(fullfile(root, 'simulation_preparation'));

    if ~isfield(opts, 'out') || isempty(opts.out)
        repo = fileparts(root);
        opts.out = fullfile(repo, 'Test-Runs', 'MESH-AUDIT', ...
                            sprintf('%s-%s', upper(pitId), upper(soilId)));
    end
    if ~isfield(opts, 'cell') || isempty(opts.cell),           opts.cell = 0.015;   end
    if ~isfield(opts, 'soil_cell') || isempty(opts.soil_cell), opts.soil_cell = 0.030; end
    if ~isfield(opts, 'antenna') || isempty(opts.antenna),     opts.antenna = 'dipole'; end
    if ~isfield(opts, 'freq') || isempty(opts.freq),           opts.freq = 0.865;    end

    % ---------------- scene ----------------
    scene = create_pit(pitId, soilId, opts);

    surfs = struct('tag', {}, 'name', {}, 'role', {}, 'axis', {}, ...
                   'coord', {}, 'r1', {}, 'r2', {});
    extra = struct('x', [], 'y', [], 'z', []);

    switch lower(opts.antenna)
        case 'a1diy'
            spec = a1_diy_spec(opts);
            [scene, surfs, extra] = insert_a1diy(scene, spec, opts);
        case 'dipole'
            [spec, scene, surfs, extra] = insert_dipole_audit(scene, opts);
        otherwise
            spec = struct('id', 'none');
    end

    if ~isfield(opts, 'omit_rebar') || isempty(opts.omit_rebar)
        opts.omit_rebar = true;
    end
    if opts.omit_rebar
        keep = true(1, numel(scene.components));
        for k = 1:numel(scene.components)
            if strncmp(scene.components(k).material, 'steel_Fe500D', 12)
                keep(k) = false;
            end
        end
        scene.components = scene.components(keep);
    end
    scene.bounds = scene_bounds(scene.components);

    % ---------------- voxelise: the real grid ----------------
    vox = struct();
    vox.cell = opts.cell;
    vox.soil_cell = opts.soil_cell;
    vox.extra_faces = extra;
    vox.omit_rebar = opts.omit_rebar;
    vox.verbose = true;

    fprintf('\n=== voxelising %s-%s + %s ===\n', upper(pitId), upper(soilId), opts.antenna);
    grid = voxelise_scene(scene, vox);

    % ---------------- write ----------------
    if ~exist(opts.out, 'dir'), mkdir(opts.out); end

    % raw occupancy for the viewer
    fid = fopen(fullfile(opts.out, 'mesh_slices.bin'), 'w');
    fwrite(fid, grid.idx(:), 'uint8');
    fclose(fid);

    % metadata
    meta = struct();
    meta.pit = pitId;
    meta.soil = soilId;
    meta.antenna = opts.antenna;
    meta.freq_GHz = opts.freq;
    meta.nx = grid.nx; meta.ny = grid.ny; meta.nz = grid.nz;
    meta.cells = grid.cells;
    meta.x_mm = grid.grid.x * 1e3;
    meta.y_mm = grid.grid.y * 1e3;
    meta.z_mm = grid.grid.z * 1e3;
    meta.keys = grid.keys;
    meta.voxel_m3 = grid.voxel_m3;
    meta.geom_m3 = grid.geom_m3;
    meta.expected_m3 = grid.expected_m3;
    meta.overlap_m3 = grid.overlap_m3;
    meta.pass = grid.pass;
    meta.unassigned_m3 = grid.unassigned_m3;
    meta.spec = spec;

    % per-material cell counts (what the viewer colours by)
    counts = zeros(1, numel(grid.keys));
    for k = 1:numel(grid.keys)
        counts(k) = sum(grid.idx(:) == k);
    end
    meta.cell_count = counts;

    fid = fopen(fullfile(opts.out, 'mesh_audit.json'), 'w');
    fprintf(fid, '%s', jsonencode(meta));
    fclose(fid);

    % surfaces, if any
    if ~isempty(surfs)
        fid = fopen(fullfile(opts.out, 'surfaces.json'), 'w');
        fprintf(fid, '%s', jsonencode(surfs));
        fclose(fid);
    end

    % ---------------- audit text ----------------
    ap = fullfile(opts.out, 'audit.txt');
    fid = fopen(ap, 'w');
    fprintf(fid, 'MESH AUDIT  %s-%s + %s\n', upper(pitId), upper(soilId), opts.antenna);
    fprintf(fid, '=====================================\n\n');
    fprintf(fid, 'Grid:      %d x %d x %d = %d cells (%.2f M)\n', ...
            grid.nx, grid.ny, grid.nz, grid.cells, grid.cells/1e6);
    fprintf(fid, 'Cell size: %.1f mm volume, %.1f mm soil\n\n', ...
            opts.cell*1e3, opts.soil_cell*1e3);

    fprintf(fid, 'Extents (mm):\n');
    fprintf(fid, '  x: %8.1f .. %8.1f\n', grid.grid.x(1)*1e3, grid.grid.x(end)*1e3);
    fprintf(fid, '  y: %8.1f .. %8.1f\n', grid.grid.y(1)*1e3, grid.grid.y(end)*1e3);
    fprintf(fid, '  z: %8.1f .. %8.1f\n\n', grid.grid.z(1)*1e3, grid.grid.z(end)*1e3);

    fprintf(fid, '%-24s %10s %10s %8s\n', 'material', 'cells', 'voxel m3', 'geom m3');
    for k = 1:numel(grid.keys)
        fprintf(fid, '%-24s %10d %10.5f %10.5f\n', grid.keys{k}, ...
                counts(k), grid.voxel_m3(k), grid.geom_m3(k));
    end

    fprintf(fid, '\nVolume check: %s\n', ternary(grid.pass, 'PASS', 'FAIL'));
    fprintf(fid, '  unassigned: %.6f m3\n', grid.unassigned_m3);
    for k = 1:numel(grid.keys)
        rel = abs(grid.voxel_m3(k) - grid.expected_m3(k)) / max(grid.expected_m3(k), eps);
        fprintf(fid, '  %-22s rel err %.2e\n', grid.keys{k}, rel);
    end
    fclose(fid);

    fprintf('\n  wrote %s\n', opts.out);
    fprintf('  grid %d x %d x %d = %.2f M cells\n', grid.nx, grid.ny, grid.nz, grid.cells/1e6);
    if ~grid.pass
        fprintf('  WARNING: volume check FAILED\n');
    end

    out = struct('dir', opts.out, 'grid', grid, 'surfs', surfs, 'spec', spec);
end

function [spec, scene, surfs, extra] = insert_dipole_audit(scene, opts)

    % Printed half-wave dipole at the paver surface, as used in the openEMS
    % study. Metal is emitted as PEC sheets, matching how insert_a1diy works, so
    % the voxel grid carries no sliver cells for the arms.

    c = scene.config;
    cav = scene.bounds.cavity;
    cx = (cav.min(1) + cav.max(1)) / 2;
    cy = (cav.min(2) + cav.max(2)) / 2;

    % Antenna plane = paver top face.
    zPaverTop = c.roof.strip.thickness ...        % structural strip
              + c.roof.paver.thickness ...        % + paver
              ;                                   % measured from the tray floor
    % tray floor is the structural strip top minus the recess depth; take the
    % scene's own idea of grade instead of recomputing it
    zGround = scene.bounds.structure.max(3);
    zAnt = zGround;

    spec = struct();
    spec.id = 'dipole133';
    spec.label = 'Printed 133 mm half-wave dipole on the paver surface';
    spec.length = 0.133;
    spec.width  = 0.012;
    spec.gap    = 0.004;
    spec.centre = [cx, cy];
    spec.z      = zAnt;
    spec.z_ground = zGround;
    spec.paver_top_z = zPaverTop;

    % PEC sheets: the two arms, in the z plane at the paver surface
    armLen = spec.length / 2;
    surfs = struct('tag', {}, 'name', {}, 'role', {}, 'axis', {}, ...
                   'coord', {}, 'r1', {}, 'r2', {});
    surfs(end+1) = mk(201, 'dipole_arm_xp', 'pec', 'z', zAnt, ...
                      [cx + spec.gap/2, cx + armLen], [cy - spec.width/2, cy + spec.width/2]);
    surfs(end+1) = mk(202, 'dipole_arm_xn', 'pec', 'z', zAnt, ...
                      [cx - armLen, cx - spec.gap/2], [cy - spec.width/2, cy + spec.width/2]);
    surfs(end+1) = mk(203, 'dipole_drive', 'surfacecurrent', 'x', cx, ...
                      [cy - spec.width/4, cy + spec.width/4], [zAnt, zAnt]);

    % Grid planes that must exist so every sheet edge lands on a plane
    extra = struct();
    extra.x = unique([cx - armLen, cx - spec.gap/2, cx, cx + spec.gap/2, cx + armLen]);
    extra.y = unique([cy - spec.width/2, cy, cy + spec.width/2]);
    extra.z = unique([zAnt]);
end

function s = mk(tag, name, role, axis, coord, r1, r2)
    s = struct('tag', tag, 'name', name, 'role', role, 'axis', axis, ...
               'coord', coord, 'r1', r1, 'r2', r2);
end

function v = ternary(c, a, b)
    if c, v = a; else, v = b; end
end
