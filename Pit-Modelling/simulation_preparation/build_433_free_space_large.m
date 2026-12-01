function build_433_free_space_large(opts)
% 3 m free-space box for the matched 433 MHz patch.
% 3 m = 4.33 lambda at 433 MHz, matching the electrical size of the
% 1.5 m box at 865 MHz.
%
%   build_433_free_space_large()

    if nargin < 1 || isempty(opts), opts = struct(); end
    pit_root = fileparts(fileparts(mfilename('fullpath')));
    proj_root = fileparts(pit_root);
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', ...
            'S7-433-rescaled', 'free-space', 'final_box3m');
    end
    if ~isfield(opts, 'feed_offset') || isempty(opts.feed_offset), opts.feed_offset = 0.070; end
    if ~isfield(opts, 'cell') || isempty(opts.cell), opts.cell = 0.040; end
    if ~isfield(opts, 'soil_cell') || isempty(opts.soil_cell), opts.soil_cell = 0.080; end

    tier = 'C'; tier_dir = ['tier' tier];
    base = create_pit('R1', 'S2', struct());
    prov = make_provenance('assumption', 'high', 'provisional', ...
        '3 m free-space box for 433 MHz convergence.');
    airbox = box_component('S7.AIR3', '433 3 m free-space box', 'environment', 'air', ...
        [-1.200, -1.275, -0.750], [3.000, 3.000, 2.000], 'solid', prov);
    scene = base;
    scene.components = airbox;
    scene.case_name = 'A1-433-free-space-3m';
    scene.bounds = scene_bounds(scene.components);

    spec = a1_433_spec(opts);
    [scene, surfs, extra] = insert_probe(scene, spec, opts);
    surfs = surfs(~strcmp({surfs.role}, 'flux'));
    scene.bounds = scene_bounds(scene.components);

    vox = struct();
    vox.cell = opts.cell; vox.soil_cell = opts.soil_cell;
    vox.extra_faces = extra; vox.omit_rebar = false; vox.verbose = true;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== 433 MHz 3 m free-space box ===\n');
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'data', fullfile('data', tier_dir), 'configs' };
    for k = 1:numel(dirs)
        d = fullfile(opts.out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end
    mesh_path = fullfile(opts.out, 'meshes', 'r1_a1_433_box3m_tierC.msh');
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));
    p = probe_spec(spec, opts);
    save(fullfile(opts.out, 'data', tier_dir, 'r1_a1_433_box3m_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    fid = fopen(fullfile(opts.out, 'reports', 'mesh-audit-433-box3m.txt'), 'w');
    fprintf(fid, '433 MHz 3 m free-space mesh audit\n');
    fprintf(fid, 'Patch %.3f x %.3f mm\n', spec.patch*1e3);
    fprintf(fid, 'Ground %.3f x %.3f mm\n', spec.ground*1e3);
    fprintf(fid, 'Foam %.3f mm; feed %.3f mm\n', spec.foam_thickness*1e3, spec.feed_offset*1e3);
    fprintf(fid, 'Box 3 x 3 x 2 m; cell %.1f mm\n', opts.cell*1e3);
    fprintf(fid, 'Cells %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    fprintf(fid, 'Mesh %s\n', mesh_path);
    if all(grid.pass), fprintf(fid, 'AUDIT: PASS\n'); else, fprintf(fid, 'AUDIT: FAIL\n'); end
    fclose(fid);

    d = dir(mesh_path);
    fprintf('  mesh %.1f MB, %.3f M cells, PASS=%d\n', ...
        d.bytes/1e6, grid.cells/1e6, all(grid.pass));
end
