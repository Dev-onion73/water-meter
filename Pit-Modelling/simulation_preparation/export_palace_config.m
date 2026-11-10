% export_palace_config.m
% Palace eigenmode config for a voxel mesh written by export_palace_mesh.
%
%   export_palace_config('pit.json', materials, opts)
%
% materials: struct array with fields em.epsilon_r, em.conductivity
%            (one entry per physical volume tag, in order)

function export_palace_config(path, materials, opts)

    if nargin < 3, opts = struct(); end
    if ~isfield(opts, 'mesh'),   opts.mesh = 'pit.msh'; end
    if ~isfield(opts, 'target'), opts.target = 0.35;     end
    if ~isfield(opts, 'modes'),  opts.modes = 3;         end
    if ~isfield(opts, 'order'),  opts.order = 1;         end
    if ~isfield(opts, 'output'), opts.output = 'postpro'; end
    if ~isfield(opts, 'tolerance'), opts.tolerance = 1e-8; end

    cfg.Problem.Type = 'Eigenmode';
    cfg.Problem.Verbose = 1;
    cfg.Problem.Output = opts.output;

    cfg.Model.Mesh = opts.mesh;
    cfg.Model.L0 = 1.0;

    mats = struct('Attributes', {}, 'Permeability', {}, ...
                  'Permittivity', {}, 'Conductivity', {});
    for k = 1:numel(materials)
        mats(k).Attributes = {k};   % cell so jsonencode emits an array
        mats(k).Permeability = materials(k).em.relative_mu;
        mats(k).Permittivity = materials(k).em.epsilon_r;
        mats(k).Conductivity = materials(k).em.conductivity;
    end
    cfg.Domains.Materials = num2cell(mats);   % cell -> JSON array

    cfg.Boundaries.PEC.Attributes = {100};

    cfg.Solver.Order = opts.order;
    cfg.Solver.Device = 'CPU';
    cfg.Solver.Eigenmode.N = opts.modes;
    cfg.Solver.Eigenmode.Tol = opts.tolerance;
    cfg.Solver.Eigenmode.Target = opts.target;
    cfg.Solver.Eigenmode.Save = 1;
    cfg.Solver.Linear.Type = 'Default';
    cfg.Solver.Linear.KSPType = 'GMRES';
    cfg.Solver.Linear.Tol = 1e-10;

    fid = fopen(path, 'w');
    fprintf(fid, '%s\n', jsonencode(cfg));
    fclose(fid);
end
