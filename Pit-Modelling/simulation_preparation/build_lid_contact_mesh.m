function build_lid_contact_mesh(opts)
% Build the A1-diy probe antenna touching the underside of the concrete lid.
%
% Ground plane at z = 0.565 m, patch at z = 0.575 m. The cover underside is
% z = 0.575 m, so the patch is in direct contact with the cover. The recess
% between the cavity ceiling (z = 0.500 m) and cover underside (z = 0.575 m)
% is modelled as an explicit air block.
%
%   build_lid_contact_mesh()
%   build_lid_contact_mesh(struct('out', '/path/to/S3-lid-contact'))

    if nargin < 1 || isempty(opts), opts = struct(); end
    pit_root = fileparts(fileparts(mfilename('fullpath')));
    proj_root = fileparts(pit_root);
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', 'S3-lid-contact');
    end
    if ~isfield(opts, 'air_above') || isempty(opts.air_above), opts.air_above = 0.300; end
    if ~isfield(opts, 'omit_rebar') || isempty(opts.omit_rebar), opts.omit_rebar = true; end

    tier = 'C';
    tier_dir = ['tier' tier];
    cell_size = 0.025;
    soil_cell = 0.050;

    scene = create_pit('R1', 'S2', opts);

    % Opening recess: from the cavity ceiling to the cover underside.
    prov = make_provenance('assumption', 'high', 'provisional', ...
        'Air-filled roof opening recess between cavity ceiling and lid underside.');
    recess = box_component('R1.AIR.RECESS', 'Roof opening recess', 'air', ...
        'air', [0.100, 0.100, 0.500], [0.400, 0.250, 0.075], 'void', prov);
    scene.components(end+1) = recess;
    scene.bounds = scene_bounds(scene.components);

    spec = a1_diy_spec(struct('stack_centre_z', 0.570));  % ground 0.565, patch 0.575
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
    vox.cell = cell_size;
    vox.soil_cell = soil_cell;
    vox.extra_faces = extra;
    vox.omit_rebar = opts.omit_rebar;
    vox.verbose = true;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    fprintf('\n=== voxelising R1-S2 + A1-diy lid-contact (Tier %s) ===\n', tier);
    grid = voxelise_scene(scene, vox);

    dirs = { 'meshes', 'reports', 'viewer', 'figures', 'data', ...
             fullfile('data', tier_dir), fullfile('configs', tier_dir) };
    for k = 1:numel(dirs)
        d = fullfile(opts.out, dirs{k});
        if ~exist(d, 'dir'), mkdir(d); end
    end

    mesh_path = fullfile(opts.out, 'meshes', ...
        sprintf('r1_a1diy_probe_lid_contact_tier%s.msh', tier));
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));

    p = probe_spec(spec, opts);
    save(fullfile(opts.out, 'data', tier_dir, ...
        'r1_a1diy_probe_lid_contact_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    write_lid_audit(fullfile(opts.out, 'reports', ...
        sprintf('mesh-audit-lid-contact-tier%s.txt', tier)), ...
        grid, surfs, spec, p, scene, mesh_path);

    d = dir(mesh_path);
    fprintf('\n  mesh:   %s (%.1f MB)\n', mesh_path, d.bytes/1e6);
    fprintf('  data:   %s\n', fullfile(opts.out, 'data', tier_dir, ...
        'r1_a1diy_probe_lid_contact_grid.mat'));
    fprintf('  cells:  %.3f M (%d x %d x %d)\n', ...
        grid.cells/1e6, grid.nx, grid.ny, grid.nz);
    fprintf('  patch z %.4f m; cover underside 0.5750 m\n', spec.patch_z);
end

function write_lid_audit(path, grid, surfs, spec, p, scene, mesh_path)
    fid = fopen(path, 'w');
    fprintf(fid, 'R1-S2 + A1-diy lid-contact mesh audit\n');
    fprintf(fid, '========================================\n\n');
    fprintf(fid, 'Grid:      %d x %d x %d\n', grid.nx, grid.ny, grid.nz);
    fprintf(fid, 'Cells:     %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    d = dir(mesh_path);
    fprintf(fid, 'Mesh file: %.1f MB\n', d.bytes/1e6);
    fprintf(fid, 'Mesh path: %s\n\n', mesh_path);

    fprintf(fid, 'Grid extents (m):\n');
    fprintf(fid, '  x: %.4f .. %.4f\n', grid.grid.x(1), grid.grid.x(end));
    fprintf(fid, '  y: %.4f .. %.4f\n', grid.grid.y(1), grid.grid.y(end));
    fprintf(fid, '  z: %.4f .. %.4f\n\n', grid.grid.z(1), grid.grid.z(end));

    fprintf(fid, 'Antenna:\n');
    fprintf(fid, '  patch:       %.3f x %.3f mm\n', spec.patch * 1e3);
    fprintf(fid, '  ground:      %.3f x %.3f mm\n', spec.ground * 1e3);
    fprintf(fid, '  centre:      [%.3f %.3f %.3f] m\n', ...
        spec.centre(1), spec.centre(2), spec.stack_centre_z);
    fprintf(fid, '  ground z:    %.4f m\n', spec.ground_z);
    fprintf(fid, '  patch z:     %.4f m\n', spec.patch_z);
    fprintf(fid, '  lid contact: patch at cover underside (0.5750 m)\n\n');

    fprintf(fid, 'Bare-wire probe:\n');
    fprintf(fid, '  feed point:  [%.5f %.5f] m\n', p.feed_x, p.feed_y);
    fprintf(fid, '  pin:         %.3f mm square, z %.4f .. %.4f m\n', ...
        p.pin * 1e3, p.z0, p.z1);
    fprintf(fid, '  hole:        %.3f mm square\n', p.hole * 1e3);
    fprintf(fid, '  port:        air annulus at z = %.4f m, tag 105\n', p.z0);
    fprintf(fid, '  LumpedPort:  R = %.1f ohm, Direction +R\n\n', p.R);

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

    if all(grid.pass)
        fprintf(fid, '\nAUDIT: PASS\n');
    else
        fprintf(fid, '\nAUDIT: FAIL\n');
    end
    fclose(fid);
end
