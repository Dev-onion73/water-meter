% estimate_palace_case.m
% Estimate the Palace mesh size and memory before writing anything.
%
%   res = estimate_palace_case(scene, opts)
%
% opts.voxel must carry cell, soil_cell, extra_faces, local, omit_rebar.
% opts.max_rss_gb       working budget (default 8)
% opts.bytes_per_cell   conservative Peak-RSS constant (default 3.0 kB/cell)
%
% Returns:
%   res.tier, res.cells, res.nx/ny/nz
%   res.est_mesh_bytes, res.est_peak_bytes, res.over_budget
%   res.opts_voxel  (the selected cell/soil_cell, ready for voxelise_scene)
%
% Tiers coarsen only the structure/soil caps. The antenna local refinement
% (5 mm x/y, 2.5 mm z) and the extra faces are preserved.

function res = estimate_palace_case(scene, opts)

    if nargin < 2 || isempty(opts), opts = struct(); end
    if ~isfield(opts, 'voxel') || isempty(opts.voxel)
        opts.voxel = struct();
    end
    if ~isfield(opts, 'max_rss_gb'), opts.max_rss_gb = 8; end
    if ~isfield(opts, 'bytes_per_cell'), opts.bytes_per_cell = 3.0e3; end

    tiers = { ...
        'A', 0.015, 0.030; ...
        'B', 0.020, 0.040; ...
        'C', 0.025, 0.050 };

    max_bytes = opts.max_rss_gb * 1e9;
    res = struct();
    res.over_budget = true;
    res.opts_voxel = opts.voxel;

    fprintf('\n=== Palace resource estimate ===\n');
    fprintf('  %-4s %10s %12s %14s %14s %s\n', ...
        'tier', 'cells', 'mesh MB', 'est peak GB', 'budget GB', 'status');

    for k = 1:size(tiers, 1)
        v = opts.voxel;
        v.cell = tiers{k, 2};
        v.soil_cell = tiers{k, 3};
        v.estimate_only = true;
        v.verbose = false;

        g = voxelise_scene(scene, v);

        nodes = (g.nx + 1) * (g.ny + 1) * (g.nz + 1);
        quads = 2 * (g.ny * g.nz + g.nx * g.nz + g.nx * g.ny);
        mesh_bytes = nodes * 50 + g.cells * 90 + quads * 70;
        peak_bytes = g.cells * opts.bytes_per_cell;

        fits = peak_bytes <= max_bytes;
        status = 'over';
        if fits, status = 'FIT'; end

        fprintf('  %-4s %10.2fM %12.1f %14.2f %14.1f %s\n', ...
            tiers{k, 1}, g.cells / 1e6, mesh_bytes / 1e6, ...
            peak_bytes / 1e9, opts.max_rss_gb, status);

        if fits && res.over_budget
            res.tier = tiers{k, 1};
            res.cells = g.cells;
            res.nx = g.nx; res.ny = g.ny; res.nz = g.nz;
            res.est_mesh_bytes = mesh_bytes;
            res.est_peak_bytes = peak_bytes;
            res.over_budget = false;
            res.opts_voxel = v;
            res.opts_voxel.estimate_only = false;
        end

        if k == size(tiers, 1) && res.over_budget
            res.tier = tiers{k, 1};
            res.cells = g.cells;
            res.nx = g.nx; res.ny = g.ny; res.nz = g.nz;
            res.est_mesh_bytes = mesh_bytes;
            res.est_peak_bytes = peak_bytes;
            res.opts_voxel = v;
            res.opts_voxel.estimate_only = false;
        end
    end

    if res.over_budget
        fprintf(2, ['  WARNING: even Tier C is over the %.1f GB budget. ' ...
            'Reduce soil margin / air block or raise max_rss_gb.\n'], ...
            opts.max_rss_gb);
    else
        fprintf('  selected tier: %s (%.2f M cells, est peak %.1f GB)\n', ...
            res.tier, res.cells / 1e6, res.est_peak_bytes / 1e9);
    end
end
