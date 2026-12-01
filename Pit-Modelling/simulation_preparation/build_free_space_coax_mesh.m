% build_free_space_coax_mesh.m
% Build the G2 free-space A1-diy with a coax-cable feed and internal coaxial
% LumpedPort.
%
%   build_free_space_coax_mesh()
%
% This is the alternate-port G2 model selected after the bare-wire air-annulus
% LumpedPort stalled in free space. The coax cable runs from a port plane at
% z = -340 mm to the ground plane at z = 245 mm; the pin continues through the
% 10 mm foam to the patch.
%
% Output:
%   <out>/meshes/r1_a1diy_probe_tierC.msh
%   <out>/data/tierC/r1_a1diy_probe_grid.mat
%   <out>/configs/tierC/r1_a1diy_probe_driven_tierC.json
%   <out>/reports/mesh-audit-freespace-coax-tierC.txt

function build_free_space_coax_mesh(opts)

    if nargin < 1 || isempty(opts), opts = struct(); end

    pit_root = fileparts(fileparts(mfilename('fullpath')));  % .../Pit-Modelling
    proj_root = fileparts(pit_root);                          % .../water-meter
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', ...
            'S2-probe-freespace-coax');
    end
    if ~isfield(opts, 'air_above') || isempty(opts.air_above), opts.air_above = 0.0; end
    if ~isfield(opts, 'flux_z') || isempty(opts.flux_z), opts.flux_z = 0.750; end

    tier = 'C';
    tier_dir = ['tier' tier];

    base = create_pit('R1', 'S2', struct());
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'G2 free-space coax domain: 0.9 x 0.9 x 0.9 m air box.');
    airbox = box_component('G2.AIR', 'Free-space air box', 'environment', 'air', ...
        [-0.150, -0.225, -0.350], [0.900, 0.900, 0.900], 'solid', prov);

    scene = base;
    scene.components = airbox;
    scene.case_name = 'A1-diy-free-space-coax';
    scene.bounds = scene_bounds(scene.components);

    spec = a1_diy_spec();
    [scene, surfs, extra, p] = insert_coax_lumped(scene, spec, opts);
    scene.bounds = scene_bounds(scene.components);

    % No flux/FarField postprocessing for this free-space G2 gate. The top
    % boundary is Absorbing; the flux sheet would duplicate it.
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

    fprintf('\n=== voxelising G2 free-space A1-diy + coax feed ===\n');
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

    export_probe_config(tier, opts.out, struct('post', 'probes'));

    write_coax_audit(fullfile(opts.out, 'reports', ...
        sprintf('mesh-audit-freespace-coax-tier%s.txt', tier)), ...
        grid, surfs, spec, p, scene, mesh_path);

    d = dir(mesh_path);
    fprintf('\n  mesh:   %s (%.1f MB)\n', mesh_path, d.bytes/1e6);
    fprintf('  grid:   %s\n', fullfile(opts.out, 'data', tier_dir, ...
        'r1_a1diy_probe_grid.mat'));
    fprintf('  config: %s\n', fullfile(opts.out, 'configs', tier_dir, ...
        'r1_a1diy_probe_driven_tierC.json'));
    fprintf('  cells:  %.3f M (%d x %d x %d)\n', ...
        grid.cells/1e6, grid.nx, grid.ny, grid.nz);
end

function write_coax_audit(path, grid, surfs, spec, p, scene, mesh_path)

    fid = fopen(path, 'w');
    fprintf(fid, 'G2 free-space A1-diy + coax-feed mesh audit\n');
    fprintf(fid, '==============================================\n\n');
    fprintf(fid, 'Grid:      %d x %d x %d\n', grid.nx, grid.ny, grid.nz);
    fprintf(fid, 'Cells:     %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    d = dir(mesh_path);
    fprintf(fid, 'Mesh file: %.1f MB\n', d.bytes/1e6);
    fprintf(fid, 'Mesh path: %s\n\n', mesh_path);

    fprintf(fid, 'Grid extents (m):\n');
    fprintf(fid, '  x: %.4f .. %.4f\n', grid.grid.x(1), grid.grid.x(end));
    fprintf(fid, '  y: %.4f .. %.4f\n', grid.grid.y(1), grid.grid.y(end));
    fprintf(fid, '  z: %.4f .. %.4f\n\n', grid.grid.z(1), grid.grid.z(end));

    fprintf(fid, 'A1-diy:\n');
    fprintf(fid, '  patch:    %.3f x %.3f mm\n', spec.patch * 1e3);
    fprintf(fid, '  ground:   %.3f x %.3f mm\n', spec.ground * 1e3);
    fprintf(fid, '  foam:     %.3f mm, eps_r %.3f\n', ...
        spec.foam_thickness * 1e3, spec.foam_epsr);
    fprintf(fid, '  ground z: %.4f m, patch z %.4f m\n', spec.ground_z, spec.patch_z);
    fprintf(fid, '  feed:     [%.5f %.5f] m\n\n', spec.drive_x, spec.drive_y);

    fprintf(fid, 'Coax feed:\n');
    fprintf(fid, '  port plane:  z = %.4f m (internal LumpedPort)\n', p.z_port);
    fprintf(fid, '  PTFE:        %.3f x %.3f mm, eps_r 2.1, sigma 2e-5 S/m\n', ...
        p.coax * 1e3, p.coax * 1e3);
    fprintf(fid, '  pin:         %.3f mm square\n', p.pin * 1e3);
    fprintf(fid, '  outer:       PEC walls on the PTFE box\n');
    fprintf(fid, '  port:        annulus tag 105, R = 50 ohm, Direction +R\n');
    fprintf(fid, '  length:      %.4f m from port to ground\n\n', p.z0 - p.z_port);

    fprintf(fid, 'Voxel volumes (m^3):\n');
    fprintf(fid, '  %-16s %12s %12s %8s\n', 'material', 'voxel', 'expected', 'pass');
    for k = 1:numel(grid.keys)
        fprintf(fid, '  %-16s %12.6f %12.6f %8d\n', grid.keys{k}, ...
            grid.voxel_m3(k), grid.expected_m3(k), grid.pass(k));
    end
    fprintf(fid, '  unassigned: %.6f\n\n', grid.unassigned_m3);

    fprintf(fid, 'Surfaces:\n');
    for k = 1:numel(surfs)
        s = surfs(k);
        fprintf(fid, '  tag %3d  %-20s %-12s axis %s  coord %.4f  r1 [%.5f %.5f]  r2 [%.5f %.5f]\n', ...
            s.tag, s.name, s.role, s.axis, s.coord, ...
            s.r1(1), s.r1(2), s.r2(1), s.r2(2));
    end
    pass = all(grid.pass);
    if pass
        fprintf(fid, '\nAUDIT: PASS\n');
    else
        fprintf(fid, '\nAUDIT: FAIL\n');
    end
    fclose(fid);
end
