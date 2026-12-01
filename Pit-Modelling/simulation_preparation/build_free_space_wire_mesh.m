% build_free_space_wire_mesh.m
% G2 apples-to-apples free-space A1-diy with the original bare-wire
% air-annulus LumpedPort, reduced to a 0.9 m box.
%
% This is the same feed as the pit and the S1 MoM probe, unlike the coax-fed
% G2 model. The domain has no air cap and no flux plane; the outer boundary is
% Absorbing. The direct SuperLU solve is used in the next run.

function build_free_space_wire_mesh(opts)

    if nargin < 1 || isempty(opts), opts = struct(); end

    pit_root = fileparts(fileparts(mfilename('fullpath')));  % .../Pit-Modelling
    proj_root = fileparts(pit_root);                          % .../water-meter
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', ...
            'S2-probe-freespace-wire');
    end
    opts.air_above = 0.0;

    tier = 'C';
    tier_dir = ['tier' tier];

    base = create_pit('R1', 'S2', struct());
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'G2 bare-wire free-space domain: 0.9 x 0.9 x 0.9 m air box.');
    airbox = box_component('G2.AIR', 'Free-space air box', 'environment', 'air', ...
        [-0.150, -0.225, -0.350], [0.900, 0.900, 0.900], 'solid', prov);

    scene = base;
    scene.components = airbox;
    scene.case_name = 'A1-diy-free-space-wire';
    scene.bounds = scene_bounds(scene.components);

    spec = a1_diy_spec();
    [scene, surfs, extra] = insert_probe(scene, spec, opts);
    scene.bounds = scene_bounds(scene.components);
    p = probe_spec(spec, opts);

    % No flux/FarField postprocessing; the top boundary is Absorbing.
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

    fprintf('\n=== voxelising G2 bare-wire free-space ===\n');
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
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    cfg = struct('post', 'probes');
    if isfield(opts, 'delta') && opts.delta
        cfg.direction = '+Z';
    end
    export_probe_config(tier, opts.out, cfg);

    d = dir(mesh_path);
    fprintf('\n  mesh:   %s (%.1f MB)\n', mesh_path, d.bytes/1e6);
    fprintf('  cells:  %.3f M (%d x %d x %d)\n', ...
        grid.cells/1e6, grid.nx, grid.ny, grid.nz);
end
