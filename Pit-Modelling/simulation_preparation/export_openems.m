% export_openems.m
% Build an openEMS deck directly from a pit scene, and optionally run it.
%
%   out = export_openems('R1','S2')                      % build + run
%   out = export_openems('R1','S2',struct('run',false))  % build only
%   out = export_openems('R2','S2',struct('concrete','wet'))
%
% Why no voxeliser: openEMS takes overlapping boxes with priorities natively,
% so the scene can be emitted as-is. No booleans, no mesh file, no tag
% discovery.
%
% Material priority (higher wins):
%   steel 60 | lid 55 | cover concrete 52 | structural concrete 50 |
%   paver 45 | air 40 | soil 30
% Air sits below concrete on purpose: the cavity never overlaps a wall, and if
% it ever did, concrete should win.

function out = export_openems(pitId, soilId, opts)

    if nargin < 2 || isempty(soilId), soilId = 'S2'; end
    if nargin < 3 || isempty(opts), opts = struct(); end
    if ~isfield(opts, 'run'),        opts.run = true;        end
    if ~isfield(opts, 'cell'),       opts.cell = 15e-3;      end
    if ~isfield(opts, 'soil_cell'),  opts.soil_cell = 30e-3; end
    if ~isfield(opts, 'f0'),         opts.f0 = 0.40e9;       end
    if ~isfield(opts, 'cw'),         opts.cw = false;         end
    if ~isfield(opts, 'nrts'),       opts.nrts = 6000;        end

    cfg = project_config();
    scene = create_pit(pitId, soilId, opts);
    name  = case_name(scene);

    addpath('/home/Monke/opt/openEMS/share/CSXCAD/matlab');
    addpath('/home/Monke/opt/openEMS/share/openEMS/matlab');
    setenv('PATH', ['/home/Monke/opt/openEMS/bin:' getenv('PATH')]);

    unit = 1e-3;    % geometry in mm

    % ---------------- materials ----------------
    CSX = InitCSX();
    keys = unique({scene.components.material});
    for i = 1:numel(keys)
        m = lookup_material(scene.materials, keys{i});
        CSX = AddMaterial(CSX, keys{i});
        CSX = SetMaterialProperty(CSX, keys{i}, ...
            'Epsilon', m.em.epsilon_r, ...
            'Mue',     m.em.relative_mu, ...
            'Kappa',   m.em.conductivity);
    end

    % ---------------- geometry ----------------
    for k = 1:numel(scene.components)
        c = scene.components(k);
        CSX = AddBox(CSX, c.material, priority_of(c.material), ...
            c.origin / unit, (c.origin + c.size) / unit);
    end

    % ---------------- source and monitor ----------------
    cav = scene.bounds.cavity;
    ctr = (cav.min + cav.max) / 2;

    CSX = AddExcitation(CSX, 'exc', 0, [0 0 1]);
    CSX = AddBox(CSX, 'exc', 100, ...
        (ctr - 15e-3) / unit, (ctr + 15e-3) / unit);

    % Dump away from the source, otherwise the recorded maximum is just the
    % excitation amplitude and every pit returns the same number.
    % Point-like sample: ~3 cells across, so the recorded peak is the field at
    % a fixed physical location rather than an average over a patch that changes
    % size with the grid.
    dmp = ctr + [150e-3, 50e-3, 0];
    h = 1.5 * opts.cell;
    dumpOpts = {'DumpType', 0, 'DumpMode', 0, 'FileType', 1};
    if opts.cw, dumpOpts = [dumpOpts, {'Interval', 500}]; end
    CSX = AddDump(CSX, 'Et', dumpOpts{:});
    CSX = AddBox(CSX, 'Et', 0, (dmp - h) / unit, (dmp + h) / unit);

    % ASCII E-field probe, offset from the source so it does not sit in the
    % excitation box. Dumps are compressed VTK and cannot be read from MATLAB;
    % the probe file is plain text.
    prb = ctr + [40e-3, 0, 0];
    CSX = AddProbe(CSX, 'Eprobe', 2, 'weight', [0 0 1]);
    CSX = AddBox(CSX, 'Eprobe', 0, ...
        (prb - 7.5e-3) / unit, (prb + 7.5e-3) / unit);

    % ---------------- mesh ----------------
    b = scene.bounds.all;
    s = scene.bounds.structure;
    pad = 50e-3;

    mx = graded(b.min(1), b.max(1), s.min(1) - pad, s.max(1) + pad, ...
        opts.cell, opts.soil_cell);
    my = graded(b.min(2), b.max(2), s.min(2) - pad, s.max(2) + pad, ...
        opts.cell, opts.soil_cell);
    mz = graded(b.min(3), b.max(3), s.min(3) - pad, s.max(3) + pad, ...
        opts.cell, opts.soil_cell);

    CSX = DefineRectGrid(CSX, unit, ...
        struct('x', mx / unit, 'y', my / unit, 'z', mz / unit));

    % ---------------- FDTD ----------------
    if opts.cw
        FDTD = InitFDTD('NrTS', opts.nrts);
        FDTD = SetSinusExcite(FDTD, opts.f0);
    else
        FDTD = InitFDTD('NrTS', opts.nrts, 'EndCriteria', 1e-3);
        FDTD = SetGaussExcite(FDTD, opts.f0, 0.60e9);
    end
    FDTD = SetBoundaryCond(FDTD, ...
        {'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8'});

    simPath = fullfile(tempdir, ['pit_' name]);
    if exist(simPath, 'dir'), rmdir(simPath, 's'); end
    mkdir(simPath);

    WriteOpenEMS(fullfile(simPath, 'model.xml'), FDTD, CSX);

    out.name  = name;
    out.cells = (numel(mx) - 1) * (numel(my) - 1) * (numel(mz) - 1);
    out.path  = simPath;
    out.mesh  = struct('x', mx, 'y', my, 'z', mz);

    fprintf('  %s: %d x %d x %d cells = %.2f M\n', name, ...
        numel(mx) - 1, numel(my) - 1, numel(mz) - 1, out.cells / 1e6);

    if ~opts.run
        fprintf('  deck written (not run): %s\n', simPath);
        return;
    end

    t0 = tic;
    RunOpenEMS(simPath, 'model.xml', ...
        '--engine=multithreaded --numThreads=8', struct('Silent', 1));
    out.runtime_s = toc(t0);

    out.maxE = max_field(simPath);
    fprintf('  runtime %.1f s, max|E| in cavity = %.3g V/m\n', ...
        out.runtime_s, out.maxE);
end

% ---------------------------------------------------------------- helpers

function p = priority_of(key)

    if strncmp(key, 'steel_Fe500D', 12),      p = 60;   % rebar inside concrete
    elseif strcmp(key, 'steel_mild_lid'),     p = 55;
    elseif strcmp(key, 'concrete_M30'),       p = 52;
    elseif strcmp(key, 'concrete_M25'),       p = 50;
    elseif strcmp(key, 'concrete_paver'),     p = 45;
    elseif strcmp(key, 'air'),                p = 40;
    else,                                     p = 30;   % any soil / surround
    end
end

function m = lookup_material(materials, key)

    idx = find(strcmp({materials.key}, key), 1);
    if isempty(idx)
        error('export_openems:material', 'Unknown material key "%s".', key);
    end
    m = materials(idx);
end

function v = graded(lo, hi, flo, fhi, fine, coarse)

    flo = max(flo, lo);  fhi = min(fhi, hi);

    v = [lo hi];
    if flo > lo, v = [v, lo:coarse:flo]; end
    v = [v, flo:fine:fhi]; %#ok<AGROW>
    if fhi < hi, v = [v, fhi:coarse:hi]; end

    v = unique(round(v / 1e-6) * 1e-6);
end

function mx = max_field(simPath)

    mx = 0;

    files = dir(fullfile(simPath, '*.h5'));
    for i = 1:numel(files)
        f = fullfile(simPath, files(i).name);
        try
            g = h5info(f, '/FieldData/TD');
            for d = 1:numel(g.Datasets)
                x = double(h5read(f, ['/FieldData/TD/' g.Datasets(d).Name]));
                if isnumeric(x) && ~isempty(x)
                    mx = max(mx, max(abs(x(:))));
                end
            end
        catch
            % not a time-domain field dump
        end
    end

    if mx > 0, return; end

    f = fullfile(simPath, 'Eprobe');
    if ~exist(f, 'file'), return; end
    fid = fopen(f, 'r');
    while ~feof(fid)
        line = fgetl(fid);
        if isempty(line) || line(1) == '%', continue; end
        v = sscanf(line, '%f');
        if numel(v) >= 4
            mx = max(mx, max(abs(v(2:4))));
        end
    end
    fclose(fid);
end
