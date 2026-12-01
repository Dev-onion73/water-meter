% build_palace_antenna_case.m
% Build the R1 + A1-diy Palace case: voxel mesh, internal PEC/drive surfaces,
% and driven configs.
%
%   build_palace_antenna_case('R1','S2', opts)
%
% Options:
%   out          output directory (required)
%   air_above    air block above grade in metres (default 0.300)
%   flux_z       upward flux plane height (default 0.750)
%   omit_rebar   drop steel_Fe500D components (default true)
%   loss         'full' (base config), plus none/low/mid/full variants
%   freq         driven frequency in GHz (default 0.865)
%   max_rss_gb   budget for the tier estimator (default 8)
%   antenna      overrides for a1_diy_spec: centre, stack_centre_z, ground_z
%
% Output:
%   <out>/r1_a1diy.msh
%   <out>/r1_a1diy_driven.json
%   <out>/r1_a1diy_driven_{none,low,mid,full}.json
%   <out>/r1_a1diy_grid.mat
%   <out>/mesh-audit.txt

function build_palace_antenna_case(pitId, soilId, opts)

    if nargin < 2 || isempty(soilId), soilId = 'S2'; end
    if nargin < 3 || isempty(opts), opts = struct(); end
    if ~isfield(opts, 'out') || isempty(opts.out)
        error('build_palace_antenna_case:out', 'opts.out is required.');
    end
    if ~isfield(opts, 'air_above'), opts.air_above = 0.300; end
    if ~isfield(opts, 'flux_z'), opts.flux_z = 0.750; end
    if ~isfield(opts, 'omit_rebar'), opts.omit_rebar = true; end
    if ~isfield(opts, 'loss'), opts.loss = 'full'; end
    if ~isfield(opts, 'freq'), opts.freq = 0.865; end
    if ~isfield(opts, 'max_rss_gb'), opts.max_rss_gb = 8; end

    % ---------------- scene ----------------
    scene = create_pit(pitId, soilId, opts);

    if isfield(opts, 'antenna') && ~isempty(opts.antenna), spec = a1_diy_spec(opts.antenna); else, spec = a1_diy_spec(); end
    [scene, surfs, extra] = insert_a1diy(scene, spec, opts);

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
    vox.cell = 0.015;
    vox.soil_cell = 0.030;
    vox.extra_faces = extra;
    vox.omit_rebar = opts.omit_rebar;
    vox.local.min = [spec.centre(1) - spec.ground(1)/2 - 0.010, ...
                     spec.centre(2) - spec.ground(2)/2 - 0.010, ...
                     spec.ground_z - 0.005];
    vox.local.max = [spec.centre(1) + spec.ground(1)/2 + 0.010, ...
                     spec.centre(2) + spec.ground(2)/2 + 0.010, ...
                     spec.patch_z + 0.005];
    vox.local.cap = [0.005, 0.005, 0.0025];

    % ---------------- estimate and select tier ----------------
    res = estimate_palace_case(scene, struct( ...
        'voxel', vox, 'max_rss_gb', opts.max_rss_gb));
    vox = res.opts_voxel;
    vox.verbose = true;

    % ---------------- voxelise ----------------
    fprintf('\n=== voxelising %s-%s + A1-diy ===\n', upper(pitId), upper(soilId));
    grid = voxelise_scene(scene, vox);

    % ---------------- output ----------------
    if ~exist(opts.out, 'dir'), mkdir(opts.out); end

    mesh_path = fullfile(opts.out, 'r1_a1diy.msh');
    export_palace_mesh(grid, mesh_path, struct('surfaces', surfs));

    configs = {'none', 'low', 'mid', 'full'};
    for k = 1:numel(configs)
        export_palace_driven_config( ...
            fullfile(opts.out, sprintf('r1_a1diy_driven_%s.json', configs{k})), ...
            grid, scene.materials, struct( ...
                'mesh', 'r1_a1diy.msh', ...
                'freq', opts.freq, ...
                'loss', configs{k}, ...
                'surfaces', surfs));
    end

    % Base config = full loss, used for palace -dry-run.
    export_palace_driven_config( ...
        fullfile(opts.out, 'r1_a1diy_driven.json'), ...
        grid, scene.materials, struct( ...
            'mesh', 'r1_a1diy.msh', ...
            'freq', opts.freq, ...
            'loss', opts.loss, ...
            'surfaces', surfs));

    save(fullfile(opts.out, 'r1_a1diy_grid.mat'), ...
        'grid', 'surfs', 'extra', 'spec', 'scene', '-v7');

    write_audit(fullfile(opts.out, 'mesh-audit.txt'), res, grid, surfs, spec, scene);

    fprintf('\n  mesh:   %s\n', mesh_path);
    fprintf('  config: %s\n', fullfile(opts.out, 'r1_a1diy_driven.json'));
    fprintf('  tier:   %s, %.2f M cells, mesh %.1f MB\n', ...
        res.tier, res.cells / 1e6, res.est_mesh_bytes / 1e6);
end

function write_audit(path, res, grid, surfs, spec, scene)

    fid = fopen(path, 'w');
    fprintf(fid, 'R1 + A1-diy Palace mesh audit\n');
    fprintf(fid, '==============================\n\n');
    fprintf(fid, 'Tier:            %s\n', res.tier);
    fprintf(fid, 'Grid:            %d x %d x %d\n', grid.nx, grid.ny, grid.nz);
    fprintf(fid, 'Cells:           %d (%.3f M)\n', grid.cells, grid.cells / 1e6);
    fprintf(fid, 'Estimated mesh:  %.1f MB\n', res.est_mesh_bytes / 1e6);
    fprintf(fid, 'Estimated peak:  %.2f GB\n\n', res.est_peak_bytes / 1e9);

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
    fprintf(fid, '  patch z:     %.4f m\n', spec.patch_z);
    fprintf(fid, '  drive x:     %.5f m\n\n', spec.drive_x);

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
        fprintf(fid, '  tag %3d  %-16s %-14s axis %s  coord %.4f  r1 [%.4f %.4f]  r2 [%.4f %.4f]\n', ...
            s.tag, s.name, s.role, s.axis, s.coord, s.r1(1), s.r1(2), s.r2(1), s.r2(2));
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
    fclose(fid);
end
