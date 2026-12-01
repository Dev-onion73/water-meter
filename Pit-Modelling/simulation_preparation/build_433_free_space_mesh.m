function build_433_free_space_mesh(opts)
% Build the 433 MHz scaled A1-Diy free-space mesh.
%
%   build_433_free_space_mesh()
%   build_433_free_space_mesh(struct('feed_offset', 0.075, 'out', ...))

    if nargin < 1 || isempty(opts), opts = struct(); end
    pit_root = fileparts(fileparts(mfilename('fullpath')));
    proj_root = fileparts(pit_root);
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', ...
            'S7-433-rescaled', 'free-space');
    end
    if ~isfield(opts, 'air_above') || isempty(opts.air_above), opts.air_above = 0.0; end

    tier = 'C'; tier_dir = ['tier' tier];
    base = create_pit('R1', 'S2', struct());
    prov = make_provenance('assumption', 'high', 'provisional', ...
        '433 MHz free-space box.');
    airbox = box_component('S7.AIR', '433 free-space box', 'environment', 'air', ...
        [-0.450, -0.525, -0.350], [1.500, 1.500, 1.300], 'solid', prov);
    scene = base;
    scene.components = airbox;
    scene.case_name = 'A1-433-free-space';
    scene.bounds = scene_bounds(scene.components);

    spec = a1_433_spec(opts);
    [scene, surfs, extra] = insert_probe(scene, spec, opts);
    % The fixed flux plane is not needed here (SurfaceFlux uses the outer
    % boundary); remove it to avoid a coincident tag-104/tag-100 face.
    surfs = surfs(~strcmp({surfs.role}, 'flux'));
    scene.bounds = scene_bounds(scene.components);

    vox = struct();
    vox.cell = 0.025; vox.soil_cell = 0.050;
    vox.extra_faces = extra; vox.omit_rebar = false; vox.verbose = true;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== voxelising 433 MHz free-space patch (ground %.1f x %.1f mm) ===\n', ...
        spec.ground(1)*1e3, spec.ground(2)*1e3);
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'figures', 'data', fullfile('data', tier_dir), ...
             fullfile('configs', tier_dir), 'source' };
    for k = 1:numel(dirs)
        d = fullfile(opts.out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end

    mesh_path = fullfile(opts.out, 'meshes', 'r1_a1_433_free_space_tierC.msh');
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));
    p = probe_spec(spec, opts);
    save(fullfile(opts.out, 'data', tier_dir, 'r1_a1_433_free_space_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    fid = fopen(fullfile(opts.out, 'reports', 'mesh-audit-433-free-space.txt'), 'w');
    fprintf(fid, '433 MHz scaled A1-Diy free-space mesh audit\n');
    fprintf(fid, '=============================================\n');
    fprintf(fid, 'Patch:  %.3f x %.3f mm\n', spec.patch*1e3);
    fprintf(fid, 'Ground: %.3f x %.3f mm\n', spec.ground*1e3);
    fprintf(fid, 'Feed offset: %.3f mm, feed x %.5f m\n', ...
        spec.feed_offset*1e3, spec.drive_x);
    fprintf(fid, 'Ground z %.4f, patch z %.4f\n', spec.ground_z, spec.patch_z);
    fprintf(fid, 'Cells: %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    fprintf(fid, 'Mesh: %s\n', mesh_path);
    fprintf(fid, 'Unassigned: %.6f m3\n', grid.unassigned_m3);
    if all(grid.pass), fprintf(fid, 'AUDIT: PASS\n'); else, fprintf(fid, 'AUDIT: FAIL\n'); end
    fclose(fid);

    d = dir(mesh_path);
    fprintf('  mesh %s (%.1f MB), %.3f M cells, PASS=%d\n', ...
        mesh_path, d.bytes/1e6, grid.cells/1e6, all(grid.pass));
    fprintf('  feed offset %.2f mm, feed x %.5f m\n', ...
        spec.feed_offset*1e3, spec.drive_x);
end
