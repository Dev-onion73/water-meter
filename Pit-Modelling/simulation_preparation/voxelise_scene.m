% voxelise_scene.m
% Rectilinear voxel model of a pit scene, plus a per-material volume audit.
%
%   out = voxelise_scene('R2','S2');
%   out = voxelise_scene(scene, opts);      % pre-built, modified scene
%
% The grid is built from the scene's own face coordinates, so every box face
% lies exactly on a grid plane: no staircase, no booleans, no tag discovery.
% Cells are then assigned by material priority, and the resulting volumes are
% compared against the exact box geometry (net of overlaps).
%
% Options:
%   cell            structure-region cap (default 15 mm)
%   soil_cell       outside-structure cap (default 30 mm)
%   extra_faces     struct with x/y/z vectors of additional required planes
%   local           struct with min/max (3-vectors) and cap (3-vector) for a
%                   locally refined box (used for the antenna)
%   omit_rebar      drop steel_Fe500D components (default false)
%   estimate_only   build the grid lines and return cell counts only
%   verbose         print the audit (default true)
%
% This is the geometry half of the S2 bridge. It needs no solver.

function out = voxelise_scene(pitId, soilId, opts)

    if isstruct(pitId)
        scene = pitId;
        if nargin < 2 || isempty(soilId)
            opts = struct();
        elseif isstruct(soilId)
            opts = soilId;
        else
            opts = struct();
        end
    else
        if nargin < 2 || isempty(soilId), soilId = 'S2'; end
        if nargin < 3 || isempty(opts), opts = struct(); end
        scene = create_pit(pitId, soilId, opts);
    end

    if ~isfield(opts, 'cell'),          opts.cell = 15e-3;      end
    if ~isfield(opts, 'soil_cell'),     opts.soil_cell = 30e-3; end
    if ~isfield(opts, 'verbose'),       opts.verbose = true;    end
    if ~isfield(opts, 'extra_faces'),   opts.extra_faces = struct(); end
    if ~isfield(opts, 'omit_rebar'),    opts.omit_rebar = false; end
    if ~isfield(opts, 'estimate_only'), opts.estimate_only = false; end

    name  = case_name(scene);
    comps = scene.components;

    if opts.omit_rebar
        keep = true(1, numel(comps));
        for k = 1:numel(comps)
            if strncmp(comps(k).material, 'steel_Fe500D', 12)
                keep(k) = false;
            end
        end
        comps = comps(keep);
    end

    % ---------------- grid ----------------
    b = scene.bounds.all;
    s = scene.bounds.structure;
    pad = 50e-3;

    ox = arrayfun(@(c) c.origin(1), comps);
    oy = arrayfun(@(c) c.origin(2), comps);
    oz = arrayfun(@(c) c.origin(3), comps);
    sx = arrayfun(@(c) c.size(1), comps);
    sy = arrayfun(@(c) c.size(2), comps);
    sz = arrayfun(@(c) c.size(3), comps);

    fx = [ox, ox + sx];
    fy = [oy, oy + sy];
    fz = [oz, oz + sz];
    if isfield(opts.extra_faces, 'x'), fx = [fx, opts.extra_faces.x]; end
    if isfield(opts.extra_faces, 'y'), fy = [fy, opts.extra_faces.y]; end
    if isfield(opts.extra_faces, 'z'), fz = [fz, opts.extra_faces.z]; end

    if isfield(opts, 'local') && ~isempty(opts.local)
        lx = local1d(opts.local, 1);
        ly = local1d(opts.local, 2);
        lz = local1d(opts.local, 3);
    else
        lx = []; ly = []; lz = [];
    end

    x = face_grid(fx, s.min(1), s.max(1), opts.cell, opts.soil_cell, lx);
    y = face_grid(fy, s.min(2), s.max(2), opts.cell, opts.soil_cell, ly);
    z = face_grid(fz, s.min(3), s.max(3), opts.cell, opts.soil_cell, lz);

    keyList = unique({comps.material});
    nk = numel(keyList);
    pri = zeros(1, nk);
    for k = 1:nk, pri(k) = priority_of(keyList{k}); end

    if opts.estimate_only
        out.name = name;
        out.grid = struct('x', x, 'y', y, 'z', z);
        out.keys = keyList;
        out.nx = numel(x) - 1;
        out.ny = numel(y) - 1;
        out.nz = numel(z) - 1;
        out.cells = out.nx * out.ny * out.nz;
        out.estimate_only = true;
        if opts.verbose
            fprintf('  estimate: %d x %d x %d = %.2f M cells\n', ...
                out.nx, out.ny, out.nz, out.cells / 1e6);
        end
        return;
    end

    idx = zeros(numel(x) - 1, numel(y) - 1, numel(z) - 1, 'uint8');

    % Assign in ascending priority so higher-priority materials overwrite.
    [~, order] = sort(pri);
    for k = order
        sel = find(strcmp({comps.material}, keyList{k}));
        for c = sel
            [i0, i1] = span(x, comps(c).origin(1), comps(c).origin(1) + comps(c).size(1));
            [j0, j1] = span(y, comps(c).origin(2), comps(c).origin(2) + comps(c).size(2));
            [k0, k1] = span(z, comps(c).origin(3), comps(c).origin(3) + comps(c).size(3));
            idx(i0:i1-1, j0:j1-1, k0:k1-1) = k;
        end
    end

    % ---------------- volumes ----------------
    dx = diff(x); dy = diff(y); dz = diff(z);
    V2 = dx(:) * dy(:)';

    vox = zeros(1, nk);
    for k = 1:nk
        m = (idx == k);
        v = 0;
        for kk = 1:numel(dz)
            v = v + dz(kk) * sum(sum(m(:, :, kk) .* V2));
        end
        vox(k) = v;
    end

    geom = zeros(1, nk);
    for k = 1:nk
        sel = strcmp({comps.material}, keyList{k});
        geom(k) = sum(arrayfun(@(c) prod(c.size), comps(sel)));
    end

    % Overlap removed from each material by higher-priority neighbours.
    overlap = zeros(1, nk);
    for a = 1:numel(comps)
        pa = priority_of(comps(a).material);
        for b = 1:numel(comps)
            if a == b, continue; end
            if strcmp(comps(a).material, comps(b).material), continue; end
            if priority_of(comps(b).material) <= pa, continue; end
            v = box_overlap(comps(a), comps(b));
            if v > 0
                ka = find(strcmp(keyList, comps(a).material), 1);
                overlap(ka) = overlap(ka) + v;
            end
        end
    end

    expected = geom - overlap;
    relerr = abs(vox - expected) ./ max(expected, eps);
    pass = relerr < 1e-3;

    out.name = name;
    out.grid = struct('x', x, 'y', y, 'z', z);
    out.idx = idx;
    out.keys = keyList;
    out.voxel_m3 = vox;
    out.geom_m3 = geom;
    out.overlap_m3 = overlap;
    out.expected_m3 = expected;
    out.pass = pass;
    out.nx = numel(x) - 1;
    out.ny = numel(y) - 1;
    out.nz = numel(z) - 1;
    out.cells = numel(idx);
    out.unassigned_m3 = sum(sum(sum((idx == 0) .* reshape( ...
        cell_volume(V2, dz), size(idx)))));

    if opts.verbose
        report(out, scene);
    end
end

% ---------------------------------------------------------------- helpers

function l = local1d(local, axis)

    l.min = local.min(axis);
    l.max = local.max(axis);
    l.cap = local.cap(axis);
end

function report(out, scene)

    fprintf('\n=== %s voxel audit ===\n', out.name);
    fprintf('  cells: %d x %d x %d = %d (%.2f M)\n', ...
        out.nx, out.ny, out.nz, out.cells, out.cells / 1e6);
    fprintf('  unassigned (outside every component): %.4f m^3\n', out.unassigned_m3);

    fprintf('  %-16s %12s %12s %12s %8s\n', 'material', 'geom m^3', 'voxel m^3', 'expected', '');
    total = 0;
    for k = 1:numel(out.keys)
        fprintf('  %-16s %12.6f %12.6f %12.6f %8s\n', out.keys{k}, ...
            out.geom_m3(k), out.voxel_m3(k), out.expected_m3(k), ...
            ternary(out.pass(k)));
        total = total + out.voxel_m3(k);
    end

    fprintf('  total assigned volume: %.6f m^3\n', total);
    if all(out.pass)
        fprintf('  AUDIT: PASS\n');
    else
        fprintf('  AUDIT: FAIL\n');
    end
end

function s = ternary(tf)

    if tf, s = 'ok'; else, s = 'FAIL'; end
end

function v = cell_volume(V2, dz)

    v = zeros(1, 1, numel(dz));
    for k = 1:numel(dz)
        v(1, 1, k) = dz(k);
    end
    v = V2 .* v;
end

function [i0, i1] = span(v, lo, hi)

    i0 = nearest(v, lo);
    i1 = nearest(v, hi);
    if i1 <= i0
        error('voxelise:span', 'Degenerate span for [%g, %g].', lo, hi);
    end
end

function i = nearest(v, x)

    [~, i] = min(abs(v - x));
    if abs(v(i) - x) > 1e-6
        error('voxelise:grid', 'Coordinate %g is not on the grid.', x);
    end
end

function v = face_grid(faces, smin, smax, fine, coarse, local)

    faces = unique(round(faces / 1e-9) * 1e-9);
    v = faces(1);

    for i = 1:numel(faces) - 1
        a = faces(i);  b = faces(i + 1);
        mid = (a + b) / 2;

        if ~isempty(local) && mid >= local.min && mid <= local.max
            cap = local.cap;
        elseif mid >= smin && mid <= smax
            cap = fine;
        else
            cap = coarse;
        end

        n = max(1, ceil((b - a) / cap - 1e-9));
        v = [v, a + (b - a) * (1:n) / n]; %#ok<AGROW>
    end

    v = unique(round(v / 1e-9) * 1e-9);
end

function p = priority_of(key)

    if strcmp(key, 'foam_xps'),           p = 42;
    elseif strcmp(key, 'ptfe'),           p = 70;
    elseif strncmp(key, 'steel_Fe500D', 12),  p = 60;
    elseif strcmp(key, 'steel_mild_lid'), p = 55;
    elseif strcmp(key, 'concrete_M30'),   p = 52;
    elseif strcmp(key, 'concrete_M25'),   p = 50;
    elseif strcmp(key, 'concrete_paver'), p = 45;
    elseif strcmp(key, 'air'),            p = 40;
    else,                                 p = 30;
    end
end

function v = box_overlap(a, b)

    lo = max(a.origin, b.origin);
    hi = min(a.origin + a.size, b.origin + b.size);
    d = hi - lo;
    if any(d <= 0), v = 0; return; end
    v = prod(d);
end
