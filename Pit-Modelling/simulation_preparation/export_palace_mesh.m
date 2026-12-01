% export_palace_mesh.m
% Write a Gmsh 2.2 mesh directly from a voxel grid (see voxelise_scene.m).
%
%   export_palace_mesh(grid, 'case.msh')
%   export_palace_mesh(grid, 'case.msh', struct('surfaces', surfs))
%
% grid.x, grid.y, grid.z  node coordinates in metres
% grid.idx                material index per cell (uint8)
% grid.keys               material name per index
%
% Physical groups:
%   volume tag k      -> keys{k}
%   surface tag 100   -> outer boundary (Absorbing)
%   surface tags in opts.surfaces -> internal PEC / SurfaceCurrent / flux sheets
%
% opts.surfaces fields: tag, name, axis ('x'|'y'|'z'), coord, r1, r2
%   axis 'z': r1 = x range, r2 = y range
%   axis 'x': r1 = y range, r2 = z range
%   axis 'y': r1 = x range, r2 = z range
%
% Why not gmsh: booleans destroy physical tags. The grid already knows every
% cell's material and every boundary face, so the file is written directly.

function export_palace_mesh(grid, path, opts)

    if nargin < 3 || isempty(opts), opts = struct(); end
    if ~isfield(opts, 'surfaces') || isempty(opts.surfaces)
        opts.surfaces = struct('tag', {}, 'name', {}, 'axis', {}, ...
                               'coord', {}, 'r1', {}, 'r2', {});
    end

    if isfield(grid, 'grid')
        g = grid.grid;
        x = g.x;  y = g.y;  z = g.z;
        idx = grid.idx;
        keys = grid.keys;
    else
        x = grid.x;  y = grid.y;  z = grid.z;
        idx = grid.idx;
        keys = grid.keys;
    end
    nx = numel(x) - 1;  ny = numel(y) - 1;  nz = numel(z) - 1;

    % MFEM/Palace requires strictly positive element attributes. The
    % unassigned access-opening cells are physically air; map tag 0 to the
    % air tag so the solver mesh has no attribute-0 elements.
    air_idx = find(strcmp(keys, 'air'), 1);
    if ~isempty(air_idx)
        idx(idx == 0) = air_idx;
    end

    surfaces = opts.surfaces;

    % ---------------- physical names ----------------
    nk = numel(keys);
    surf_tags = unique([surfaces.tag]);
    fid = fopen(path, 'w');
    fprintf(fid, '$MeshFormat\n2.2 0 8\n$EndMeshFormat\n');
    fprintf(fid, '$PhysicalNames\n%d\n', nk + 1 + numel(surf_tags));
    for k = 1:nk
        fprintf(fid, '3 %d "%s"\n', k, keys{k});
    end
    fprintf(fid, '2 100 "Absorbing"\n');
    for s = 1:numel(surf_tags)
        k = find([surfaces.tag] == surf_tags(s), 1);
        fprintf(fid, '2 %d "%s"\n', surf_tags(s), surfaces(k).name);
    end
    fprintf(fid, '$EndPhysicalNames\n');

    % ---------------- nodes ----------------
    nn = (nx + 1) * (ny + 1) * (nz + 1);
    fprintf(fid, '$Nodes\n%d\n', nn);

    chunk = 100000;
    for k0 = 0:nz
        % All nodes on this z-plane, ordered by k then j then i
        [J, I] = ndgrid(0:ny, 0:nx);          % ny+1 by nx+1
        zz = z(k0 + 1);
        ids = node_id(I(:), J(:), k0, nx, ny);
        X = x(I(:) + 1)';  Y = y(J(:) + 1)';
        M = [ids, X, Y, repmat(zz, numel(ids), 1)];
        write_rows(fid, '%d %.9g %.9g %.9g\n', M, chunk);
    end
    fprintf(fid, '$EndNodes\n');

    % ---------------- elements ----------------
    nbc = boundary_count(nx, ny, nz);
    nsc = surface_quad_count(x, y, z, surfaces);
    ne = nx * ny * nz;
    fprintf(fid, '$Elements\n%d\n', ne + nbc + nsc);

    write_hexes(fid, idx, nx, ny, nz, chunk);

    % Outer boundary, unique element ids.
    id = write_boundary(fid, nx, ny, nz, chunk);
    write_surfaces(fid, x, y, z, surfaces, id, chunk);

    fprintf(fid, '$EndElements\n');
    fclose(fid);
end

% ---------------------------------------------------------------- nodes

function id = node_id(i, j, k, nx, ny)

    id = 1 + i + (nx + 1) * (j + (ny + 1) * k);
end

function M = hex_nodes(i, j, k, nx, ny)

    M = [ node_id(i - 1, j - 1, k - 1, nx, ny), ...
          node_id(i,     j - 1, k - 1, nx, ny), ...
          node_id(i,     j,     k - 1, nx, ny), ...
          node_id(i - 1, j,     k - 1, nx, ny), ...
          node_id(i - 1, j - 1, k,     nx, ny), ...
          node_id(i,     j - 1, k,     nx, ny), ...
          node_id(i,     j,     k,     nx, ny), ...
          node_id(i - 1, j,     k,     nx, ny) ];
end

% ---------------------------------------------------------------- elements

function write_hexes(fid, idx, nx, ny, nz, chunk)

    [I, J, K] = ndgrid(1:nx, 1:ny, 1:nz);   % same order as idx(:), i fastest
    I = I(:);  J = J(:);  K = K(:);
    tag = double(idx(:));
    n = numel(tag);

    for a = 1:chunk:n
        b = min(a + chunk - 1, n);
        ids = zeros(b - a + 1, 8);
        for r = a:b
            ids(r - a + 1, :) = hex_nodes(I(r), J(r), K(r), nx, ny);
        end
        M = [(a:b)', 5 * ones(b - a + 1, 1), 2 * ones(b - a + 1, 1), ...
             tag(a:b), ones(b - a + 1, 1), ids];
        write_rows(fid, FMT13, M, chunk);
    end
end

function n = boundary_count(nx, ny, nz)

    n = 2 * (ny * nz + nx * nz + nx * ny);
end

function id = write_boundary(fid, nx, ny, nz, chunk)

    faces = {'xmin', 'xmax', 'ymin', 'ymax', 'zmin', 'zmax'};
    id = 1;
    for k = 1:numel(faces)
        n = emit_faces(fid, id, nx, ny, nz, chunk, faces{k});
        id = id + n;
    end
end

function n = emit_faces(fid, idOffset, nx, ny, nz, chunk, face)

    switch face
        case 'xmin'
            [J, K] = ndgrid(1:ny, 1:nz);  I = ones(size(J));
        case 'xmax'
            [J, K] = ndgrid(1:ny, 1:nz);  I = nx * ones(size(J));
        case 'ymin'
            [I, K] = ndgrid(1:nx, 1:nz);  J = ones(size(I));
        case 'ymax'
            [I, K] = ndgrid(1:nx, 1:nz);  J = ny * ones(size(I));
        case 'zmin'
            [I, J] = ndgrid(1:nx, 1:ny);  K = ones(size(I));
        case 'zmax'
            [I, J] = ndgrid(1:nx, 1:ny);  K = nz * ones(size(I));
    end

    I = I(:);  J = J(:);  K = K(:);
    n = numel(I);

    for a = 1:chunk:n
        b = min(a + chunk - 1, n);
        ids = zeros(b - a + 1, 4);
        for r = a:b
            ids(r - a + 1, :) = face_nodes(I(r), J(r), K(r), nx, ny, face);
        end
        M = [(idOffset + a - 1: idOffset + b - 1)', ...
             3 * ones(b - a + 1, 1), 2 * ones(b - a + 1, 1), ...
             100 * ones(b - a + 1, 1), ones(b - a + 1, 1), ids];
        write_rows(fid, FMT7, M, chunk);
    end
end

function ids = face_nodes(i, j, k, nx, ny, face)

    switch face
        case 'xmin'
            ids = [node_id(i-1, j-1, k-1, nx, ny), node_id(i-1, j-1, k, nx, ny), ...
                   node_id(i-1, j,   k,   nx, ny), node_id(i-1, j,   k-1, nx, ny)];
        case 'xmax'
            ids = [node_id(i, j-1, k-1, nx, ny), node_id(i, j,   k-1, nx, ny), ...
                   node_id(i, j,   k,   nx, ny), node_id(i, j-1, k,   nx, ny)];
        case 'ymin'
            ids = [node_id(i-1, j-1, k-1, nx, ny), node_id(i,   j-1, k-1, nx, ny), ...
                   node_id(i,   j-1, k,   nx, ny), node_id(i-1, j-1, k,   nx, ny)];
        case 'ymax'
            ids = [node_id(i-1, j, k-1, nx, ny), node_id(i-1, j, k,   nx, ny), ...
                   node_id(i,   j, k,   nx, ny), node_id(i,   j, k-1, nx, ny)];
        case 'zmin'
            ids = [node_id(i-1, j-1, k-1, nx, ny), node_id(i-1, j,   k-1, nx, ny), ...
                   node_id(i,   j,   k-1, nx, ny), node_id(i,   j-1, k-1, nx, ny)];
        case 'zmax'
            ids = [node_id(i-1, j-1, k, nx, ny), node_id(i,   j-1, k, nx, ny), ...
                   node_id(i,   j,   k, nx, ny), node_id(i-1, j,   k, nx, ny)];
    end
end

% ---------------------------------------------------------------- internal surfaces

function write_surfaces(fid, x, y, z, surfaces, id_start, chunk)

    nx = numel(x) - 1;  ny = numel(y) - 1;
    id = id_start;

    for s = 1:numel(surfaces)
        su = surfaces(s);
        switch su.axis
            case 'z'
                pz = nearest_node(z, su.coord);
                I = cell_range(x, su.r1);
                J = cell_range(y, su.r2);
                [II, JJ] = ndgrid(I, J);
                II = II(:); JJ = JJ(:);
                ids = [node_id(II-1, JJ-1, pz, nx, ny), ...
                       node_id(II,   JJ-1, pz, nx, ny), ...
                       node_id(II,   JJ,   pz, nx, ny), ...
                       node_id(II-1, JJ,   pz, nx, ny)];
            case 'x'
                px = nearest_node(x, su.coord);
                J = cell_range(y, su.r1);
                K = cell_range(z, su.r2);
                [JJ, KK] = ndgrid(J, K);
                JJ = JJ(:); KK = KK(:);
                ids = [node_id(px, JJ-1, KK-1, nx, ny), ...
                       node_id(px, JJ,   KK-1, nx, ny), ...
                       node_id(px, JJ,   KK,   nx, ny), ...
                       node_id(px, JJ-1, KK,   nx, ny)];
            case 'y'
                py = nearest_node(y, su.coord);
                I = cell_range(x, su.r1);
                K = cell_range(z, su.r2);
                [II, KK] = ndgrid(I, K);
                II = II(:); KK = KK(:);
                ids = [node_id(II-1, py, KK-1, nx, ny), ...
                       node_id(II,   py, KK-1, nx, ny), ...
                       node_id(II,   py, KK,   nx, ny), ...
                       node_id(II-1, py, KK,   nx, ny)];
            otherwise
                error('export_palace_mesh:axis', 'Unknown surface axis "%s".', su.axis);
        end

        n = size(ids, 1);
        M = [(id:id + n - 1)', 3 * ones(n, 1), 2 * ones(n, 1), ...
             su.tag * ones(n, 1), ones(n, 1), ids];
        write_rows(fid, FMT7, M, chunk);
        id = id + n;
    end
end

function n = surface_quad_count(x, y, z, surfaces)

    n = 0;
    for s = 1:numel(surfaces)
        su = surfaces(s);
        switch su.axis
            case 'z'
                n = n + numel(cell_range(x, su.r1)) * numel(cell_range(y, su.r2));
            case 'x'
                n = n + numel(cell_range(y, su.r1)) * numel(cell_range(z, su.r2));
            case 'y'
                n = n + numel(cell_range(x, su.r1)) * numel(cell_range(z, su.r2));
        end
    end
end

function p = nearest_node(v, x)

    [~, p] = min(abs(v - x));
    if abs(v(p) - x) > 1e-6
        error('export_palace_mesh:grid', 'Surface coordinate %g is not on the grid.', x);
    end
    p = p - 1;            % 0-based node plane
end

function c = cell_range(v, r)

    i0 = nearest_face(v, r(1));
    i1 = nearest_face(v, r(2));
    if i1 <= i0
        error('export_palace_mesh:range', 'Degenerate surface range [%g, %g].', r(1), r(2));
    end
    c = i0:i1-1;          % 1-based cell indices
end

function i = nearest_face(v, x)

    [~, i] = min(abs(v - x));
    if abs(v(i) - x) > 1e-6
        error('export_palace_mesh:grid', 'Surface edge %g is not on the grid.', x);
    end
end

% ---------------------------------------------------------------- io

function write_rows(fid, fmt, M, chunk)

    n = size(M, 1);
    for a = 1:chunk:n
        b = min(a + chunk - 1, n);
        fprintf(fid, fmt, M(a:b, :)');
    end
end

function f = FMT13
    f = '%d %d %d %d %d %d %d %d %d %d %d %d %d\n';
end

function f = FMT7
    % Gmsh quad rows carry 5 header fields + 4 node ids = 9 fields.
    f = '%d %d %d %d %d %d %d %d %d\n';
end
