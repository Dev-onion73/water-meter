% build_free_space_common_mesh.m
% One-off common free-space model for the MATLAB/Palace solver check.
%
% Same probe-fed A1-diy geometry as the MATLAB S1 model:
%   154.02 x 100 mm driver, 300 x 250 mm ground, 10 mm foam across the ground,
%   feed at 27.72 mm, solid ground, 0.1 mm delta gap.
% Palace uses a 1.5 m box; MATLAB uses infinite free space.
%
% The copper boundary is applied after export with apply_copper_boundary.m.

function build_free_space_common_mesh(opts)

    if nargin < 1 || isempty(opts), opts = struct(); end

    pit_root = fileparts(fileparts(mfilename('fullpath')));
    proj_root = fileparts(pit_root);
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', ...
            'S2-probe-freespace-common');
    end
    opts.air_above = 0.0;
    opts.foam_ground = true;
    opts.delta = true;
    opts.gap = 0.0001;

    tier = 'C';
    tier_dir = ['tier' tier];

    base = create_pit('R1', 'S2', struct());
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'Common free-space model: 1.5 m air box, ground-sized foam.');
    airbox = box_component('G2.AIR', 'Free-space air box', 'environment', 'air', ...
        [-0.450, -0.525, -0.500], [1.500, 1.500, 1.500], 'solid', prov);

    scene = base;
    scene.components = airbox;
    scene.case_name = 'A1-diy-free-space-common';
    scene.bounds = scene_bounds(scene.components);

    spec = a1_diy_spec();
    [scene, surfs, extra] = insert_probe(scene, spec, opts);
    scene.bounds = scene_bounds(scene.components);

    % No flux/FarField sheet; the top boundary is Absorbing.
    keep = true(1, numel(surfs));
    for k = 1:numel(surfs)
        if surfs(k).tag == 104
            keep(k) = false;
        end
    end
    surfs = surfs(keep);

    vox = struct();
    vox.cell = 0.025;
    vox.soil_cell = 0.050;
    vox.extra_faces = extra;
    vox.omit_rebar = false;
    vox.verbose = true;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== voxelising common free-space model ===\n');
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'plots', 'web-viewer', 'data', ...
             fullfile('data', tier_dir), fullfile('configs', tier_dir), ...
             fullfile('logs', tier_dir) };
    for k = 1:numel(dirs)
        d = fullfile(opts.out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end

    mesh_path = fullfile(opts.out, 'meshes', ...
        sprintf('r1_a1diy_probe_tier%s.msh', tier));
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));

    save(fullfile(opts.out, 'data', tier_dir, 'r1_a1diy_probe_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'scene', '-v7');

    export_probe_config(tier, opts.out, ...
        struct('post', 'probes', 'direction', '+Z'));

    d = dir(mesh_path);
    fprintf('\n  mesh:   %s (%.1f MB)\n', mesh_path, d.bytes/1e6);
    fprintf('  cells:  %.3f M (%d x %d x %d)\n', ...
        grid.cells/1e6, grid.nx, grid.ny, grid.nz);
end
