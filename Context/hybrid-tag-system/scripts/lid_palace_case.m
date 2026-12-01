% lid_palace_case.m
% Build the KSP 600x600 lid-only Palace case: mesh, materials, driven config.
%
%   lid_palace_case()                       % defaults, writes to Test-Runs/LID-PALACE
%   lid_palace_case(struct('freq', 0.865))
%
% The geometry is the SAME source as the viewer (LID-600/mesh_audit.json and
% mesh_slices.bin), so the mesh under review is the mesh Palace solves.
%
% Cells from mesh_audit.json are in mm with x fastest, then y, then z; this
% function converts to the metre, z-fastest layout export_palace_mesh expects.

function out = lid_palace_case(opts)

    if nargin < 1 || isempty(opts), opts = struct(); end
    root = fileparts(fileparts(mfilename('fullpath')));   % Pit-Modelling
    repo = fileparts(root);
    addpath(fullfile(root, 'simulation_preparation'));

    if ~isfield(opts, 'src') || isempty(opts.src)
        opts.src = fullfile(repo, 'Test-Runs', 'MESH-AUDIT', 'LID-600');
    end
    if ~isfield(opts, 'out') || isempty(opts.out)
        opts.out = fullfile(repo, 'Test-Runs', 'LID-PALACE');
    end
    if ~isfield(opts, 'freq') || isempty(opts.freq), opts.freq = 0.865; end
    if ~isfield(opts, 'loss') || isempty(opts.loss), opts.loss = 'full'; end

    % ---------------- read the audited mesh ----------------
    meta = jsondecode(fileread(fullfile(opts.src, 'mesh_audit.json')));
    fid  = fopen(fullfile(opts.src, 'mesh_slices.bin'), 'r');
    raw  = fread(fid, inf, 'uint8=>uint8');
    fclose(fid);

    nx = meta.nx; ny = meta.ny; nz = meta.nz;
    assert(numel(raw) == nx*ny*nz, 'occupancy size does not match the grid');

    % viewer order (x fastest) -> z fastest, as export_palace_mesh wants
    a = reshape(raw, [nx, ny, nz]);       % MATLAB is column-major: first index fastest
    % a(i,j,k) already reads x fastest, y next, z slowest -- exactly the file order

    grid = struct();
    % export_palace_mesh does x(I(:)+1)' and multiplies into a column, so the
    % axis vectors must be ROWS (1 x n). jsondecode already gives rows; just
    % normalise the shape in case that changes.
    grid.x = reshape(meta.x_mm, 1, []) * 1e-3;   % mm -> m
    grid.y = reshape(meta.y_mm, 1, []) * 1e-3;
    grid.z = reshape(meta.z_mm, 1, []) * 1e-3;
    grid.idx = uint8(a);
    grid.keys = meta.keys;

    % ---------------- material properties ----------------
    % export_palace_driven_config looks materials up by `.key` (not `.name`) and
    % reads m.em.epsilon_r / conductivity / relative_mu, so match that shape.
    db = lid_materials();
    mats = struct('key', {}, 'em', {});
    for k = 1:numel(grid.keys)
        key = grid.keys{k};
        if isfield(db, key), e = db.(key); else
            e = struct('epsilon_r', 1.0, 'sigma', 0.0, 'mu_r', 1.0);
        end
        mats(end+1) = struct('key', key, 'em', struct( ...
            'epsilon_r', e.epsilon_r, 'conductivity', e.sigma, ...
            'relative_mu', e.mu_r));
    end

    % ---------------- internal sheets ----------------
    % The antenna is metal on the paver surface at z = meta.spec.z_mm, and the
    % feed is a SurfaceCurrent across the gap. Both are 2D, so they become
    % surface tags rather than volume materials.
    % spec.z is already in mm; spec.z_mm only exists in the viewer copy.
    if isfield(meta.spec, 'z_mm'), zA = meta.spec.z_mm * 1e-3;
    else,                          zA = meta.spec.z    * 1e-3; end
    L  = meta.spec.length * 1e-3 / 2;
    w  = meta.spec.width  * 1e-3 / 2;
    g  = meta.spec.gap    * 1e-3 / 2;

    % Every sheet edge must land exactly on a grid plane or the mesher cannot
    % place it. Snap each coordinate to its nearest grid line.
    snap = @(v, ax) ax(find(abs(ax - v) == min(abs(ax - v)), 1));

    L = snap(L, grid.x);  w = snap(w, grid.y);  g = snap(g, grid.x);
    zA = snap(zA, grid.z);

    surfs = struct('tag', {}, 'name', {}, 'role', {}, 'axis', {}, ...
                   'coord', {}, 'r1', {}, 'r2', {});
    surfs(end+1) = mk(201, 'dipole_arm_xp', 'pec', 'z', zA, [ g,  L], [-w, w]);
    surfs(end+1) = mk(202, 'dipole_arm_xn', 'pec', 'z', zA, [-L, -g], [-w, w]);
    % For axis 'x': r1 = y range, r2 = z RANGE. Passing [zA, zA] collapses the
    % sheet to nothing. The drive is a vertical sheet across the gap, so give it
    % a real height below the arm plane.
    % For axis 'y': r1 = x range, r2 = z range. The sheet spans the feed gap in
    % x and the PCB thickness in z, so a +X current flows within the plane.
    fw  = snap(g, grid.x);
    % The drive sheet must start on a grid plane. Take the nearest plane at or
    % below the PCB underside rather than snapping to an absolute value, which
    % lands between planes when the PCB thickness is not a multiple of dz.
    zWant = zA - meta.spec.pcb.thickness * 1e-3;
    cand  = grid.z(grid.z <= zWant + 1e-9);
    if isempty(cand), error('no grid plane below the PCB underside'); end
    zD0 = cand(end);
    surfs(end+1) = mk(203, 'dipole_drive', 'surfacecurrent', 'y', 0.0, ...
                      [-fw, fw], [zD0, zA]);

    % ---------------- write ----------------
    if ~exist(opts.out, 'dir'), mkdir(opts.out); end
    meshPath = fullfile(opts.out, 'lid600.msh');
    export_palace_mesh(grid, meshPath, struct('surfaces', surfs));

    % Probes belong to the lid, not to the R1 pit the exporter defaults to.
    % Place them on the antenna axis at heights that bracket the stack.
    % Probes must lie inside the domain. z spans -30..253 mm, so nothing above
    % 250 mm is valid -- the earlier 280 mm and 1080 mm probes were outside it
    % and Palace silently returned 0 for them.
    zTop = grid.z(end) - 0.005;
    probes = [ ...
        0.0, 0.0, zA;                          % at the antenna plane
        0.0, 0.0, zA - 0.010;                  % 10 mm below, inside the tag
        0.0, 0.0, zA - 0.080;                  % at the tray floor
        0.0, 0.0, min(zA + 0.100, zTop);       % 100 mm above
        0.0, 0.0, min(zA + 0.170, zTop);       % 170 mm above, ~lambda/2
    ];

    % Solver: the default resolves to SuperLU, a direct factorisation that OOMs
    % on 0.5 M 3D cells. The AMS preconditioner with geometric multigrid is what
    % the existing Metal-Lid runs use and it is iterative and bounded in memory.
    solver = struct( ...
        'Type', 'AMS', 'KSPType', 'GMRES', 'Tol', 1e-4, 'MaxIts', 2000, ...
        'MaxSize', 50, 'PCMatReal', true, 'PCMatShifted', true, ...
        'PCSide', 'Right', 'ComplexCoarseSolve', false, ...
        'MGMaxLevels', 10, 'MGCycleIts', 2, 'AMSMaxIts', 1, ...
        'MGAuxiliarySmoother', true, 'InitialGuess', true);

    % Electroplated 316L surface resistance at 865 MHz:
    %   Rs = 1 / (sigma * delta), delta = sqrt(2 / (2*pi*f*mu0*sigma))
    f0 = opts.freq * 1e9;
    mu0 = 4e-7 * pi;
    delta = sqrt(2 / (2*pi*f0*mu0*1.35e6));
    Rs = 1 / (1.35e6 * delta);

    cfgPath = fullfile(opts.out, 'lid600_driven.json');
    export_palace_driven_config(cfgPath, grid, mats, struct( ...
        'mesh', 'lid600.msh', 'freq', opts.freq, 'loss', opts.loss, ...
        'surfaces', surfs, 'probes', probes, 'post', 'probes', ...
        'sc_direction', '+X', 'solver', solver, ...
        'impedance', struct('Rs', Rs, 'attributes', [5 7])));   % 5 = steel, 7 = boss

    audit = fullfile(opts.out, 'README.txt');
    fid = fopen(audit, 'w');
    fprintf(fid, 'KSP 600x600 lid -- Palace case\n');
    fprintf(fid, '================================\n\n');
    fprintf(fid, 'grid      %d x %d x %d = %d cells\n', nx, ny, nz, nx*ny*nz);
    fprintf(fid, 'extent    x %.0f..%.0f  y %.0f..%.0f  z %.0f..%.0f mm\n', ...
        meta.x_mm(1), meta.x_mm(end), meta.y_mm(1), meta.y_mm(end), ...
        meta.z_mm(1), meta.z_mm(end));
    fprintf(fid, 'frequency %.3f GHz\n', opts.freq);
    fprintf(fid, 'loss      %s\n', opts.loss);
    fprintf(fid, 'skin depth %.1f um at %.3f GHz\n', delta*1e6, opts.freq);
    fprintf(fid, 'Rs         %.3f mOhm/sq (316L, impedance boundary)\n\n', Rs*1e3);
    fprintf(fid, 'materials\n');
    for k = 1:numel(mats)
        fprintf(fid, '  %-12s eps_r %6.2f  sigma %8.4g S/m\n', ...
            mats(k).key, mats(k).em.epsilon_r, mats(k).em.conductivity);
    end
    fprintf(fid, '\nsurfaces\n');
    for k = 1:numel(surfs)
        fprintf(fid, '  tag %d  %-16s %-15s axis %s\n', ...
            surfs(k).tag, surfs(k).name, surfs(k).role, surfs(k).axis);
    end
    fclose(fid);

    fprintf('  mesh   %s\n', meshPath);
    fprintf('  config %s\n', cfgPath);
    fprintf('  cells  %d (%.2f M)\n', nx*ny*nz, nx*ny*nz/1e6);

    out = struct('mesh', meshPath, 'config', cfgPath, ...
                 'grid', grid, 'mats', mats, 'surfs', surfs, 'meta', meta);
end

% ---------------------------------------------------------------- helpers
function s = mk(tag, name, role, axis, coord, r1, r2)
    s = struct('tag', tag, 'name', name, 'role', role, 'axis', axis, ...
               'coord', coord, 'r1', r1, 'r2', r2);
end

function db = lid_materials()
% Dielectric values for the lid. Where a value is not from the project
% databases it is flagged in the provenance note of mesh_audit.json.

    db = struct();

    db.air = struct('name', 'air', 'epsilon_r', 1.0, 'sigma', 0.0, 'mu_r', 1.0);

    % 316L is a LOSSY IMPEDANCE BOUNDARY, not a volume conductor: its skin depth
    % is 14.7 um here and the mesh is 600 um, so a volume conductor would be
    % 40x thinner than one cell and destroy the conditioning. Rs = 50.3 mOhm/sq.
    db.steel = struct('name', 'steel', 'epsilon_r', 1.0, 'sigma', 0.0, 'mu_r', 1.0);

    % Bedding / mortar: concrete family, moist case from concrete_database.
    db.bedding = struct('name', 'bedding', 'epsilon_r', 6.0, 'sigma', 0.035, 'mu_r', 1.0);

    % Concrete pavers, dry-ish surface layer.
    db.paver = struct('name', 'paver', 'epsilon_r', 5.0, 'sigma', 0.015, 'mu_r', 1.0);

    % The tag is a composite: PCB, potting, battery. Treat it as a low-loss
    % dielectric slab; the metal inside is modelled by the antenna sheets.
    db.tag = struct('name', 'tag', 'epsilon_r', 3.0, 'sigma', 0.005, 'mu_r', 1.0);

    % b35 brass plate and ceramic, clamped to the tray floor.
    db.piezo = struct('name', 'piezo', 'epsilon_r', 6.5, 'sigma', 0.001, 'mu_r', 1.0);

    % Machined steel post.
    % Same reasoning as the tray: a solid boss would need ~15 um cells.
    db.boss = struct('name', 'boss', 'epsilon_r', 1.0, 'sigma', 0.0, 'mu_r', 1.0);
end
