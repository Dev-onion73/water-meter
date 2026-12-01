function build_433_pit_sweep(ground_z, out, tag)
% Coarse-mesh 433 MHz pit position case for efficiency screening.
% Ground 500 x 350, patch 307.68 x 199.76, 20 mm foam, feed 70 mm.

    if nargin < 1 || isempty(ground_z), error('ground_z required'); end
    if nargin < 2 || isempty(out), error('out required'); end
    if nargin < 3 || isempty(tag), tag = sprintf('z%04d', round(ground_z*1000)); end

    tier = 'C'; tier_dir = ['tier' tier];
    opts = struct('ground_z', ground_z, 'feed_offset', 0.070, 'omit_rebar', true);

    scene = create_pit('R1', 'S2', opts);
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'Air-filled roof opening recess.');
    recess = box_component('R1.AIR.RECESS', 'Roof opening recess', 'air', ...
        'air', [0.100, 0.100, 0.500], [0.400, 0.250, 0.075], 'void', prov);
    scene.components(end+1) = recess;
    scene.bounds = scene_bounds(scene.components);

    spec = a1_433_spec(opts);
    [scene, surfs, extra] = insert_probe(scene, spec, opts);
    keep = true(1, numel(scene.components));
    for k = 1:numel(scene.components)
        if strncmp(scene.components(k).material, 'steel_Fe500D', 12), keep(k) = false; end
    end
    scene.components = scene.components(keep);
    scene.bounds = scene_bounds(scene.components);

    vox = struct();
    vox.cell = 0.040; vox.soil_cell = 0.080;
    vox.extra_faces = extra; vox.omit_rebar = true; vox.verbose = false;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== 433 pit %s: ground %.3f patch %.3f ===\n', ...
        tag, spec.ground_z, spec.patch_z);
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'data', fullfile('data', tier_dir), 'configs', 'runs' };
    for k = 1:numel(dirs)
        d = fullfile(out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end
    mesh_path = fullfile(out, 'meshes', sprintf('r1_a1_433_pit_%s_tier%s.msh', tag, tier));
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));
    p = probe_spec(spec, opts);
    save(fullfile(out, 'data', tier_dir, sprintf('r1_a1_433_pit_%s_grid.mat', tag)), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    fid = fopen(fullfile(out, 'reports', sprintf('mesh-audit-%s.txt', tag)), 'w');
    fprintf(fid, '433 pit %s\n', tag);
    fprintf(fid, 'Patch %.3f x %.3f mm; ground %.3f x %.3f mm\n', ...
        spec.patch*1e3, spec.ground*1e3, spec.ground(1)*1e3, spec.ground(2)*1e3);
    fprintf(fid, 'Foam %.3f mm; feed %.3f mm\n', spec.foam_thickness*1e3, spec.feed_offset*1e3);
    fprintf(fid, 'Ground z %.4f; patch z %.4f\n', spec.ground_z, spec.patch_z);
    fprintf(fid, 'Cells %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    fprintf(fid, 'Mesh %s\n', mesh_path);
    if all(grid.pass), fprintf(fid, 'AUDIT: PASS\n'); else, fprintf(fid, 'AUDIT: FAIL\n'); end
    fclose(fid);

    d = dir(mesh_path);
    fprintf('  %.3f M cells, %.1f MB, PASS=%d\n', grid.cells/1e6, d.bytes/1e6, all(grid.pass));
end
