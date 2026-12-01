function build_position_mesh(ground_z, out, tag)
% Build A1-diy at a specified ground-plane height for the S5 position sweep.
%
%   build_position_mesh(0.100, '/.../S5-position-sweep', 'z0100')
%
% The patch is always 10 mm above the ground plane. The roof-opening recess
% (z = 0.500 .. 0.575 m) is explicitly air so positions near the lid are
% modelled correctly.

    if nargin < 1 || isempty(ground_z), error('ground_z required'); end
    if nargin < 2 || isempty(out), error('out required'); end
    if nargin < 3 || isempty(tag), tag = sprintf('z%04d', round(ground_z*1000)); end

    pit_root = fileparts(fileparts(mfilename('fullpath')));
    tier = 'C'; tier_dir = ['tier' tier];
    cell_size = 0.025; soil_cell = 0.050;
    opts = struct('out', out, 'air_above', 0.300, 'omit_rebar', true);

    scene = create_pit('R1', 'S2', opts);

    % Opening recess from cavity ceiling to lid underside.
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'Air-filled roof opening recess between cavity ceiling and lid underside.');
    recess = box_component('R1.AIR.RECESS', 'Roof opening recess', 'air', ...
        'air', [0.100, 0.100, 0.500], [0.400, 0.250, 0.075], 'void', prov);
    scene.components(end+1) = recess;
    scene.bounds = scene_bounds(scene.components);

    spec = a1_diy_spec(struct('ground_z', ground_z));
    [scene, surfs, extra] = insert_probe(scene, spec, opts);

    keep = true(1, numel(scene.components));
    for k = 1:numel(scene.components)
        if strncmp(scene.components(k).material, 'steel_Fe500D', 12)
            keep(k) = false;
        end
    end
    scene.components = scene.components(keep);
    scene.bounds = scene_bounds(scene.components);

    vox = struct();
    vox.cell = cell_size; vox.soil_cell = soil_cell;
    vox.extra_faces = extra; vox.omit_rebar = true; vox.verbose = false;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== position %s: ground %.3f m, patch %.3f m ===\n', ...
        tag, spec.ground_z, spec.patch_z);
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'data', fullfile('data', tier_dir), ...
             fullfile('configs', tier_dir), fullfile('runs', tag) };
    for k = 1:numel(dirs)
        d = fullfile(out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end

    mesh_path = fullfile(out, 'meshes', ...
        sprintf('r1_a1diy_probe_%s_tier%s.msh', tag, tier));
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));

    p = probe_spec(spec, opts);
    save(fullfile(out, 'data', tier_dir, ...
        sprintf('r1_a1diy_probe_%s_grid.mat', tag)), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    write_audit(fullfile(out, 'reports', sprintf('mesh-audit-%s.txt', tag)), ...
        grid, surfs, spec, p, mesh_path);

    d = dir(mesh_path);
    fprintf('  %s: %.1f MB, %.3f M cells, PASS=%d\n', ...
        mesh_path, d.bytes/1e6, grid.cells/1e6, all(grid.pass));
end

function write_audit(path, grid, surfs, spec, p, mesh_path)
    fid = fopen(path, 'w');
    fprintf(fid, 'S5 position mesh audit\n');
    fprintf(fid, '======================\n\n');
    fprintf(fid, 'Grid:      %d x %d x %d\n', grid.nx, grid.ny, grid.nz);
    fprintf(fid, 'Cells:     %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    d = dir(mesh_path);
    fprintf(fid, 'Mesh file: %.1f MB\n', d.bytes/1e6);
    fprintf(fid, 'Mesh path: %s\n\n', mesh_path);
    fprintf(fid, 'Ground z: %.4f m\nPatch z:  %.4f m\n', spec.ground_z, spec.patch_z);
    fprintf(fid, 'Probe z:  %.4f .. %.4f m\n', p.z0, p.z1);
    fprintf(fid, 'Voxel volumes (m^3):\n');
    for k = 1:numel(grid.keys)
        fprintf(fid, '  %-16s %12.6f %12.6f %8d\n', grid.keys{k}, ...
            grid.voxel_m3(k), grid.expected_m3(k), grid.pass(k));
    end
    fprintf(fid, '  unassigned: %.6f\n\n', grid.unassigned_m3);
    if all(grid.pass), fprintf(fid, 'AUDIT: PASS\n'); else, fprintf(fid, 'AUDIT: FAIL\n'); end
    fclose(fid);
end
