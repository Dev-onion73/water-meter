% export_palace_driven_config.m
% Write a Palace Driven config for the antenna-in-pit case.
%
%   export_palace_driven_config(path, grid, materials, opts)
%
% grid.keys gives the physical volume tag order (1..nk). materials is the scene
% material list; entries are looked up by key so the config can never disagree
% with the mesh tags.
%
% Phase 1 excitation is a SurfaceCurrent on the feed sheet.
%
% Options:
%   mesh        mesh file name (default 'r1_a1diy.msh')
%   freq        driven frequency in GHz (default 0.865)
%   sweep       optional [min max step] in GHz; overrides freq with a Linear set
%   loss        'none' | 'low' | 'mid' | 'full'  (default 'full')
%   surfaces    surface struct from insert_a1diy (tags by role)
%   probes      N x 3 probe centres in metres
%   post        'full' (probes + flux + far field) or 'probes' (default 'full')
%   output      postprocessing directory (default 'postpro')
%   verbose     Palace verbosity (default 2)
%   solver      optional overrides:
%               Type, KSPType, Tol, MaxIts, MaxSize, PCMatReal, PCMatShifted,
%               ComplexCoarseSolve, MGMaxLevels, MGCycleIts, AMSMaxIts,
%               MGAuxiliarySmoother, InitialGuess
%
% Memory note: GMRES stores MaxSize Krylov vectors. Leaving MaxSize unset makes
% Palace use MaxIts, which on a 1.45 M-hex complex system is the OOM path.
% Lean configs set MaxSize = 30 and use the real-valued AMS preconditioner.

function export_palace_driven_config(path, grid, materials, opts)

    if nargin < 4 || isempty(opts), opts = struct(); end
    if ~isfield(opts, 'mesh'), opts.mesh = 'r1_a1diy.msh'; end
    if ~isfield(opts, 'freq'), opts.freq = 0.865; end
    if ~isfield(opts, 'loss'), opts.loss = 'full'; end
    if ~isfield(opts, 'solver'), opts.solver = struct(); end
    if ~isfield(opts, 'post'), opts.post = 'full'; end
    if ~isfield(opts, 'output'), opts.output = 'postpro'; end
    if ~isfield(opts, 'verbose'), opts.verbose = 2; end

    % ---------------- material table, in grid tag order ----------------
    nk = numel(grid.keys);
    mats = struct('Attributes', {}, 'Permeability', {}, ...
                  'Permittivity', {}, 'Conductivity', {});
    f = loss_factor(opts.loss);

    for k = 1:nk
        m = lookup_material(materials, grid.keys{k});
        mats(k).Attributes   = {k};
        mats(k).Permeability = m.em.relative_mu;
        mats(k).Permittivity = m.em.epsilon_r;
        mats(k).Conductivity = f * m.em.conductivity;
    end

    % ---------------- surface tags ----------------
    [pec_tags, sc_tags, flux_tags, lumped_tags] = surface_tags(opts);

    % ---------------- config ----------------
    cfg.Problem.Type = 'Driven';
    cfg.Problem.Verbose = opts.verbose;
    cfg.Problem.Output = opts.output;

    cfg.Model.Mesh = opts.mesh;
    cfg.Model.L0 = 1.0;
    cfg.Model.Refinement = struct();

    cfg.Domains.Materials = num2cell(mats);

    probes = probe_centres(opts);
    pstruct = struct('Index', {}, 'Center', {});
    for i = 1:size(probes, 1)
        pstruct(i).Index = i;
        pstruct(i).Center = probes(i, :);
    end
    cfg.Domains.Postprocessing.Probe = num2cell(pstruct);

    cfg.Boundaries.Absorbing.Attributes = {100};
    cfg.Boundaries.Absorbing.Order = 1;

    if ~isempty(pec_tags)
        cfg.Boundaries.PEC.Attributes = num2cell(pec_tags);
    end

    % Lossy metal as a surface impedance: Palace takes Rs in Ohm/sq per
    % attribute group. Needed when the conductor is far thinner than one cell.
    if isfield(opts, 'impedance') && ~isempty(opts.impedance)
        imp = struct();
        imp.Attributes = num2cell(opts.impedance.attributes);
        imp.Rs = opts.impedance.Rs;
        imp.Ls = 0.0;
        imp.Cs = 0.0;
        cfg.Boundaries.Impedance = {imp};
    end

    if ~isempty(sc_tags)
        sc = struct();
        sc.Index = 1;
        sc.Attributes = num2cell(sc_tags);
        if isfield(opts, 'sc_direction') && ~isempty(opts.sc_direction)
            sc.Direction = opts.sc_direction;
        else
            sc.Direction = '+Z';
        end
        cfg.Boundaries.SurfaceCurrent = {sc};
    end

    if ~isempty(lumped_tags)
        lp = struct();
        lp.Index = 1;
        lp.Attributes = num2cell(lumped_tags);
        lp.R = 50.0;
        if isfield(opts, 'lumped_direction') && ~isempty(opts.lumped_direction)
            lp.Direction = opts.lumped_direction;
        else
            lp.Direction = '+R';
        end
        lp.Excitation = 1;
        cfg.Boundaries.LumpedPort = {lp};
    end

    if strcmpi(opts.post, 'full')
        if ~isempty(flux_tags)
            fl = struct();
            fl.Index = 1;
            fl.Attributes = num2cell(flux_tags);
            fl.Type = 'Power';
            cfg.Boundaries.Postprocessing.SurfaceFlux = {fl};
        end

        ff = struct();
        ff.Attributes = {100};
        ff.NSample = 100;
        ff.ThetaPhis = [0 0; 45 0; 90 0];
        cfg.Boundaries.Postprocessing.FarField = ff;
    end

    cfg.Solver.Order = 1;
    cfg.Solver.PartialAssemblyOrder = 1;
    cfg.Solver.Device = 'CPU';

    if isfield(opts, 'sweep') && ~isempty(opts.sweep)
        sample = struct();
        sample.Type = 'Linear';
        sample.MinFreq = opts.sweep(1);
        sample.MaxFreq = opts.sweep(2);
        sample.FreqStep = opts.sweep(3);
    else
        sample = struct();
        sample.Type = 'Point';
        sample.Freq = {opts.freq};
        sample.SaveStep = 1;
    end
    cfg.Solver.Driven.Samples = {sample};

    lin = struct();
    lin.Type = 'Default';
    lin.KSPType = 'GMRES';
    lin.Tol = 1e-8;
    lin.MaxIts = 200;
    lin = apply_solver(lin, opts.solver);
    cfg.Solver.Linear = lin;

    fid = fopen(path, 'w');
    fprintf(fid, '%s\n', jsonencode(cfg));
    fclose(fid);
end

% ---------------------------------------------------------------- helpers

function lin = apply_solver(lin, s)

    fields = {'Type', 'KSPType', 'Tol', 'MaxIts', 'MaxSize', ...
              'PCMatReal', 'PCMatShifted', 'ComplexCoarseSolve', ...
              'MGMaxLevels', 'MGCycleIts', 'AMSMaxIts', ...
              'MGAuxiliarySmoother', 'InitialGuess', 'PCSide'};
    for k = 1:numel(fields)
        f = fields{k};
        if isfield(s, f) && ~isempty(s.(f))
            lin.(f) = s.(f);
        end
    end
end

function f = loss_factor(loss)

    switch lower(char(loss))
        case 'none', f = 0.0;
        case 'low',  f = 0.01;
        case 'mid',  f = 0.10;
        case 'full', f = 1.0;
        otherwise
            error('export_palace_driven_config:loss', ...
                'Unknown loss level "%s".', loss);
    end
end

function m = lookup_material(materials, key)

    idx = find(strcmp({materials.key}, key), 1);
    if isempty(idx)
        error('export_palace_driven_config:material', ...
            'Unknown material key "%s".', key);
    end
    m = materials(idx);
end

function [pec, sc, flux, lumped] = surface_tags(opts)

    pec = [101 102];
    sc = [];
    flux = 104;
    lumped = [];

    if ~isfield(opts, 'surfaces') || isempty(opts.surfaces)
        return;
    end

    pec = [];  sc = [];  flux = [];  lumped = [];
    for s = 1:numel(opts.surfaces)
        su = opts.surfaces(s);
        switch lower(su.role)
            case 'pec',            pec(end+1) = su.tag;    %#ok<AGROW>
            case 'surfacecurrent', sc(end+1) = su.tag;     %#ok<AGROW>
            case 'lumpedport',     lumped(end+1) = su.tag; %#ok<AGROW>
            case 'flux',           flux(end+1) = su.tag;   %#ok<AGROW>
        end
    end
    if isempty(pec),  pec = 101; end
    if isempty(flux), flux = 104; end

    pec = unique(pec);
    sc = unique(sc);
    flux = unique(flux);
    lumped = unique(lumped);
end

function c = probe_centres(opts)

    if isfield(opts, 'probes') && ~isempty(opts.probes)
        c = opts.probes;
        return;
    end

    % Antenna stack is centred at z = 0.250. Probe below it, above it, just
    % under the roof, and above the lid.
    c = [ ...
        0.300, 0.225, 0.100; ...
        0.300, 0.225, 0.450; ...
        0.300, 0.225, 0.490; ...
        0.300, 0.225, 0.700; ...
        0.300, 0.225, 0.850; ...
        0.450, 0.225, 0.700 ];
end
