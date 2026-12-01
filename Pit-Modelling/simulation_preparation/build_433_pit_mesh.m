function build_433_pit_mesh(opts)
% Build the matched 433 MHz scaled A1-Diy inside R1-S2 at ground z=0.400.
    if nargin < 1 || isempty(opts), opts = struct(); end
    pit_root = fileparts(fileparts(mfilename('fullpath')));
    proj_root = fileparts(pit_root);
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', ...
            'S7-433-rescaled', 'pit');
    end
    if ~isfield(opts, 'ground_z') || isempty(opts.ground_z), opts.ground_z = 0.400; end
    if ~isfield(opts, 'feed_offset') || isempty(opts.feed_offset), opts.feed_offset = 0.150; end
    if ~isfield(opts, 'omit_rebar') || isempty(opts.omit_rebar), opts.omit_rebar = true; end

    tier = 'C'; tier_dir = ['tier' tier];
    scene = create_pit('R1', 'S2', opts);
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'Air-filled roof opening recess.');
    recess = box_component('R1.AIR.RECESS', 'Roof opening recess', 'air', ...
        'air', [0.100, 0.100, 0.500], [0.400, 0.250, 0.075], 'void', prov);
    scene.components(end+1) = recess;
    scene.bounds = scene_bounds(scene.components);

    spec = a1_433_spec(opts);
    [scene, surfs, extra] = insert_probe(scene, spec, opts);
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

    vox = struct();
    vox.cell = 0.025; vox.soil_cell = 0.050;
    vox.extra_faces = extra; vox.omit_rebar = true; vox.verbose = true;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== 433 MHz pit mesh: ground %.3f, patch %.3f ===\n', ...
        spec.ground_z, spec.patch_z);
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'figures', 'viewer', 'data', ...
             fullfile('data', tier_dir), fullfile('configs', tier_dir) };
    for k = 1:numel(dirs)
        d = fullfile(opts.out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end
    mesh_path = fullfile(opts.out, 'meshes', 'r1_a1_433_pit_tierC.msh');
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));
    p = probe_spec(spec, opts);
    save(fullfile(opts.out, 'data', tier_dir, 'r1_a1_433_pit_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    fid = fopen(fullfile(opts.out, 'reports', 'mesh-audit-433-pit.txt'), 'w');
    fprintf(fid, '433 MHz scaled A1-Diy pit mesh audit\n');
    fprintf(fid, 'Patch %.3f x %.3f mm\n', spec.patch*1e3);
    fprintf(fid, 'Ground %.3f x %.3f mm\n', spec.ground*1e3);
    fprintf(fid, 'Foam %.3f mm\n', spec.foam_thickness*1e3);
    fprintf(fid, 'Ground z %.4f, patch z %.4f\n', spec.ground_z, spec.patch_z);
    fprintf(fid, 'Feed offset %.3f mm, feed x %.5f\n', spec.feed_offset*1e3, spec.drive_x);
    fprintf(fid, 'Cells %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    fprintf(fid, 'Mesh %s\n', mesh_path);
    fprintf(fid, 'Unassigned %.6f m3\n', grid.unassigned_m3);
    if all(grid.pass), fprintf(fid, 'AUDIT: PASS\n'); else, fprintf(fid, 'AUDIT: FAIL\n'); end
    fclose(fid);

    d = dir(mesh_path);
    fprintf('  mesh %.1f MB, %.3f M cells, PASS=%d\n', ...
        d.bytes/1e6, grid.cells/1e6, all(grid.pass));
end
