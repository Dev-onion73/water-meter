% build_probe_mesh.m
% Build the R1-S2 + A1-diy bare-wire probe mesh for Palace (mesh only).
%
%   build_probe_mesh()
%   build_probe_mesh(struct('tier','C','out','/path/to/S2-probe-run'))
%
% The mesh is written to <out>/meshes/r1_a1diy_probe_tier<T>.msh.
% The grid/surfaces/spec/scene are saved to <out>/data/<T>/.
% A mesh audit is written to <out>/reports/mesh-audit-tier<T>.txt.
%
% This script does not run Palace. It only builds and audits the mesh.

function build_probe_mesh(opts)

    if nargin < 1 || isempty(opts), opts = struct(); end

    pit_root = fileparts(fileparts(mfilename('fullpath')));  % .../Pit-Modelling
    proj_root = fileparts(pit_root);                          % .../water-meter

    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(proj_root, 'Antenna-Modelling', 'results', 'S2-probe-run');
    end
    if ~isfield(opts, 'tier') || isempty(opts.tier), opts.tier = 'C'; end
    if ~isfield(opts, 'air_above') || isempty(opts.air_above), opts.air_above = 0.300; end
    if ~isfield(opts, 'flux_z') || isempty(opts.flux_z), opts.flux_z = 0.750; end
    if ~isfield(opts, 'omit_rebar') || isempty(opts.omit_rebar), opts.omit_rebar = true; end

    tier = upper(opts.tier);
    tier_dir = ['tier' tier];
    switch tier
        case 'A', cell_size = 0.015; soil_cell = 0.030;
        case 'B', cell_size = 0.020; soil_cell = 0.040;
        case 'BC', cell_size = 0.0225; soil_cell = 0.045;
        case 'C', cell_size = 0.025; soil_cell = 0.050;
        otherwise
            error('build_probe_mesh:tier', 'Unknown tier "%s".', opts.tier);
    end

    % ---------------- scene and probe ----------------
    scene = create_pit('R1', 'S2', opts);
    spec  = a1_diy_spec();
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

    % ---------------- voxel options ----------------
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

    % ---------------- voxelise ----------------
    fprintf('\n=== voxelising R1-S2 + A1-diy bare-wire probe (Tier %s) ===\n', tier);
    grid = voxelise_scene(scene, vox);

    % ---------------- output ----------------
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

    p = probe_spec(spec, opts);
    save(fullfile(opts.out, 'data', tier_dir, 'r1_a1diy_probe_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'p', 'scene', '-v7');

    write_probe_audit(fullfile(opts.out, 'reports', ...
        sprintf('mesh-audit-tier%s.txt', tier)), ...
        grid, surfs, spec, p, scene, mesh_path, tier);

    d = dir(mesh_path);
    fprintf('\n  mesh:   %s (%.1f MB)\n', mesh_path, d.bytes/1e6);
    fprintf('  grid:   %s\n', fullfile(opts.out, 'data', tier_dir, ...
        'r1_a1diy_probe_grid.mat'));
    fprintf('  audit:  %s\n', fullfile(opts.out, 'reports', ...
        sprintf('mesh-audit-tier%s.txt', tier)));
    fprintf('  tier:   %s, %.2f M cells, %d x %d x %d\n', ...
        tier, grid.cells/1e6, grid.nx, grid.ny, grid.nz);
end

% ---------------------------------------------------------------- audit

function write_probe_audit(path, grid, surfs, spec, p, scene, mesh_path, tier)

    fid = fopen(path, 'w');
    fprintf(fid, 'R1-S2 + A1-diy bare-wire probe mesh audit\n');
    fprintf(fid, '==========================================\n\n');
    fprintf(fid, 'Tier:            %s\n', tier);
    fprintf(fid, 'Grid:            %d x %d x %d\n', grid.nx, grid.ny, grid.nz);
    fprintf(fid, 'Cells:           %d (%.3f M)\n', grid.cells, grid.cells/1e6);
    d = dir(mesh_path);
    fprintf(fid, 'Mesh file:       %.1f MB\n', d.bytes/1e6);
    fprintf(fid, 'Mesh path:       %s\n\n', mesh_path);

    fprintf(fid, 'Grid extents (m):\n');
    fprintf(fid, '  x: %.4f .. %.4f\n', grid.grid.x(1), grid.grid.x(end));
    fprintf(fid, '  y: %.4f .. %.4f\n', grid.grid.y(1), grid.grid.y(end));
    fprintf(fid, '  z: %.4f .. %.4f\n\n', grid.grid.z(1), grid.grid.z(end));

    fprintf(fid, 'Antenna (A1-diy):\n');
    fprintf(fid, '  patch:       %.3f x %.3f mm\n', spec.patch * 1e3);
    fprintf(fid, '  ground:      %.3f x %.3f mm\n', spec.ground * 1e3);
    fprintf(fid, '  centre:      [%.3f %.3f %.3f] m\n', ...
        spec.centre(1), spec.centre(2), spec.stack_centre_z);
    fprintf(fid, '  ground z:    %.4f m\n', spec.ground_z);
    fprintf(fid, '  patch z:     %.4f m\n\n', spec.patch_z);

    fprintf(fid, 'Bare-wire probe:\n');
    fprintf(fid, '  feed point:  [%.5f %.5f] m\n', p.feed_x, p.feed_y);
    fprintf(fid, '  pin:         %.3f mm square, z %.4f .. %.4f m\n', ...
        p.pin * 1e3, p.z0, p.z1);
    fprintf(fid, '  hole:        %.3f mm square\n', p.hole * 1e3);
    fprintf(fid, '  port:        air annulus at z = %.4f m, tag 105\n', p.z0);
    fprintf(fid, '  LumpedPort:  R = %.1f ohm, Direction +R\n', p.R);
    fprintf(fid, '  port area:   %.4f mm^2\n', p.port_area * 1e6);
    fprintf(fid, '  pin bottom:  %.4f mm^2\n\n', p.pin_bottom_area * 1e6);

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

    fprintf(fid, '\nSurface area checks:\n');
    tags = [101 102 104 105 107];
    names = {'ground (with hole)', 'patch', 'flux plane', 'probe port', 'pin (walls+bottom)'};
    fprintf(fid, '  %-20s %14s %14s %8s\n', 'surface', 'actual m^2', 'expected m^2', 'pass');
    for k = 1:numel(tags)
        a = area_by_tag(surfs, tags(k));
        e = expected_area(tags(k), spec, p);
        ok = true;
        if ~isnan(e), ok = abs(a - e) <= 1e-9 + 1e-6*abs(e); end
        if isnan(e)
            fprintf(fid, '  %-20s %14.9f %14s %8s\n', names{k}, a, '-', '-');
        else
            fprintf(fid, '  %-20s %14.9f %14.9f %8d\n', names{k}, a, e, ok);
        end
    end

    fprintf(fid, '\nMaterials in config tag order:\n');
    for k = 1:numel(grid.keys)
        idx = find(strcmp({scene.materials.key}, grid.keys{k}), 1);
        if isempty(idx)
            fprintf(fid, '  %2d %-16s (MISSING)\n', k, grid.keys{k});
        else
            m = scene.materials(idx).em;
            fprintf(fid, '  %2d %-16s eps_r %8.3f  sigma %10.3e\n', ...
                k, grid.keys{k}, m.epsilon_r, m.conductivity);
        end
    end

    pass = all(grid.pass) && ...
           abs(area_by_tag(surfs, 101) - expected_area(101, spec, p)) <= 1e-9 && ...
           abs(area_by_tag(surfs, 105) - expected_area(105, spec, p)) <= 1e-9 && ...
           abs(area_by_tag(surfs, 102) - expected_area(102, spec, p)) <= 1e-9;
    if pass
        fprintf(fid, '\nAUDIT: PASS\n');
    else
        fprintf(fid, '\nAUDIT: FAIL\n');
    end
    fclose(fid);
end

function a = area_by_tag(surfs, tag)

    a = 0;
    for k = 1:numel(surfs)
        if surfs(k).tag == tag
            a = a + (surfs(k).r1(2) - surfs(k).r1(1)) * ...
                    (surfs(k).r2(2) - surfs(k).r2(1));
        end
    end
end

function e = expected_area(tag, spec, p)

    switch tag
        case 101
            e = spec.ground(1)*spec.ground(2) - p.hole^2;
        case 102
            e = spec.patch(1)*spec.patch(2);
        case 105
            e = p.port_area;
        case 107
            e = p.pin_bottom_area + 4*p.pin*(p.z1 - p.z0);
        otherwise
            e = NaN;
    end
end
