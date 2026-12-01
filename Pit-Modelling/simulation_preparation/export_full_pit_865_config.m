% export_full_pit_865_config.m
% Write a Palace Driven config for one Full-Pit-Run-865 case.
%
%   export_full_pit_865_config(meshPath, jsonPath, c)
%
% c fields: pit, variant, soil, surround_concrete, pit_concrete, ground_z
% Optional: out_name (postprocessing dir, default derived from the mesh stem)
%
% Materials are resolved from the mesh's OWN $PhysicalNames volume tags, using
% soil_database (for the surrounding medium) and material_database (for the
% pit build), with each database entry selected by the case's moisture values.
%
% This is deliberate. The earlier S8 433 pit sweep wrote a hand-made template
% that assigned vacuum (eps_r 1, sigma 0) to the soil and all three concrete
% volumes. Verified against the mesh, whose tags 1-4 are S2, air,
% concrete_M25, concrete_M30. Its 82.85 % in-pit efficiency is therefore a
% vacuum-box result and is superseded. Nothing here may fall back to vacuum:
% an unresolved material key is a hard error.
%
% The C1 cases carry two independent moisture values: the surrounding C1
% medium uses `surround_concrete`, the pit concrete and cover use
% `pit_concrete`. They are resolved separately and must be able to differ.

function export_full_pit_865_config(meshPath, jsonPath, c)

    if ~exist(meshPath, 'file')
        error('export_full_pit_865_config:mesh', 'Mesh not found: %s', meshPath);
    end

    [~, stem] = fileparts(meshPath);

    % ---------------- geometry, from the same call the builder made ----------
    opts = struct('variant', c.variant, ...
                  'surround_concrete', c.surround_concrete, ...
                  'pit_concrete', c.pit_concrete, ...
                  'ground_z', c.ground_z, ...
                  'feed_offset', 0.02772, ...
                  'metal_lid', isfield(c, 'metal_lid') && ~isempty(c.metal_lid) && logical(c.metal_lid), ...
                  'omit_rebar', true);

    cfg = pit_config(c.pit, c.soil, opts);
    opening = create_access_opening(cfg);
    D = cfg.cavity.internal(3);

    if strcmp(cfg.roof.type, 'assembly')
        if strcmp(cfg.roof.variant, 'R2-01')
            airTop = D + cfg.roof.strip.thickness + cfg.roof.paver.thickness;
        else
            airTop = D + cfg.roof.strip.thickness - cfg.roof.plate.thickness;
        end
    else
        airTop = D + cfg.roof.thickness - cfg.cover.thickness;
    end

    % ---------------- materials, keyed by the mesh's own tags ----------------
    [tags, keys] = read_physical_volumes(meshPath);
    soilDb = soil_database(c.surround_concrete);
    matDb  = material_database(c.pit_concrete);

    mats = struct('Attributes', {}, 'Permeability', {}, ...
                  'Permittivity', {}, 'Conductivity', {});
    provenance = {};
    for k = 1:numel(tags)
        [epsr, sigma, mur, src] = resolve_material(keys{k}, soilDb, matDb);
        mats(k).Attributes   = {tags(k)};
        mats(k).Permeability = mur;
        mats(k).Permittivity = epsr;
        mats(k).Conductivity = sigma;
        provenance{end+1} = sprintf('tag %d %-14s eps_r %-6.3g sigma %-9.4g (%s)', ...
            tags(k), keys{k}, epsr, sigma, src);
    end

    % ---------------- probes ----------------
    [probes, roles] = probe_centres(c.ground_z, D, airTop, cfg);

    % ---------------- config ----------------
    outName = sprintf('postpro_%s', stem);
    if isfield(c, 'out_name') && ~isempty(c.out_name)
        outName = c.out_name;
    end

    p = struct('Index', {}, 'Center', {});
    for i = 1:size(probes, 1)
        p(i).Index = i;
        p(i).Center = probes(i, :);
    end

    % MaxSize 50 is required, not tuning: at MaxSize 30 GMRES stalls on the
    % harder geometries (R1 C1 around z=200-300 mm) at ~10 % residual after
    % 2000 iterations. Measured peak memory at MaxSize 50 is 13.0 GB, which is
    % comfortable inside the 26 GB available, so the memory-lean value of 30
    % was trading convergence for headroom that was not needed.
    lin = struct();
    lin.Type = 'AMS';
    lin.KSPType = 'GMRES';
    lin.Tol = 1e-4;
    lin.MaxIts = 2000;
    lin.MaxSize = 50;
    lin.PCMatReal = true;
    lin.PCMatShifted = true;
    lin.ComplexCoarseSolve = false;
    lin.MGMaxLevels = 10;
    lin.MGCycleIts = 2;
    lin.AMSMaxIts = 1;
    lin.MGAuxiliarySmoother = true;
    lin.InitialGuess = true;
    lin.PCSide = 'Right';

    sc = struct();
    sc.Index = 1;
    sc.Attributes = {105};
    sc.R = 50.0;
    sc.Direction = '+R';
    sc.Excitation = 1;

    copper = struct();
    copper.Attributes = {101, 102, 107};
    copper.Conductivity = 5.8e7;
    copper.Permeability = 1.0;
    copper.Thickness = 7e-5;
    copper.External = false;
    copper.Crack = true;

    fl = struct();
    fl.Index = 1;
    fl.Attributes = {104};
    fl.Type = 'Power';

    ff = struct();
    ff.Attributes = {100};
    ff.NSample = 16200;

    sample = struct();
    sample.Type = 'Point';
    sample.Freq = {0.865};
    sample.SaveStep = 1;

    out = struct();
    out.Problem = struct('Type', 'Driven', 'Verbose', 1, 'Output', outName);
    out.Model = struct('Mesh', meshPath, 'L0', 1.0, 'Refinement', struct());
    out.Domains = struct();
    out.Domains.Materials = num2cell(mats);
    out.Domains.Postprocessing = struct('Probe', {num2cell(p)});
    out.Boundaries = struct();
    out.Boundaries.Absorbing = struct('Attributes', {{100}}, 'Order', 1);
    out.Boundaries.LumpedPort = {sc};
    out.Boundaries.Conductivity = {copper};
    out.Boundaries.Postprocessing = struct( ...
        'SurfaceFlux', {{fl}}, 'FarField', ff);
    out.Solver = struct();
    out.Solver.Order = 1;
    out.Solver.PartialAssemblyOrder = 1;
    out.Solver.Device = 'CPU';
    out.Solver.Driven = struct('Samples', {{sample}});
    out.Solver.Linear = lin;

    fid = fopen(jsonPath, 'w');
    fprintf(fid, '%s\n', jsonencode(out));
    fclose(fid);

    % Probe roles sidecar. The analyzer labels probes by role, not index,
    % because omitting the below-ground probe at shallow positions shifts
    % every later index.
    side = struct();
    side.probe_roles = roles;
    side.materials = provenance;
    side.air_top = airTop;
    side.cavity_depth = D;
    side.ground_z = c.ground_z;
    fid = fopen(replace_ext(jsonPath, '.probes.json'), 'w');
    fprintf(fid, '%s\n', jsonencode(side));
    fclose(fid);
end

function out = replace_ext(p, suffix)
    [d, n] = fileparts(p);
    out = fullfile(d, [n suffix]);
end

% ---------------------------------------------------------------- helpers

function [tags, keys] = read_physical_volumes(meshPath)
% Volume entries of $PhysicalNames are the "3 <tag> \"<key>\"" lines.
    tags = [];
    keys = {};
    fid = fopen(meshPath, 'r');
    fgetl(fid); fgetl(fid); fgetl(fid);
    if ~strncmp(fgetl(fid), '$PhysicalNames', 14)
        fclose(fid);
        error('export_full_pit_865_config:mesh', '$PhysicalNames not found in %s', meshPath);
    end
    n = str2double(fgetl(fid));
    for i = 1:n
        ln = fgetl(fid);
        parts = strsplit(strtrim(ln), ' ');
        if numel(parts) >= 3 && strcmp(parts{1}, '3')
            tags(end+1) = str2double(parts{2});
            keys{end+1} = strrep(parts{3}, '"', '');
        end
    end
    fclose(fid);
end

function [epsr, sigma, mur, src] = resolve_material(key, soilDb, matDb)
% Surrounding-medium keys come from the soil database (C1 included, using the
% EXTERNAL moisture case). Everything else is a pit-build material and comes
% from the material database using the PIT moisture case.

    switch key
        case {'S1', 'S2', 'S3', 'C1'}
            idx = find(strcmp({soilDb.key}, key), 1);
            if isempty(idx)
                error('export_full_pit_865_config:material', ...
                    'Soil key "%s" not in soil_database.', key);
            end
            m = soilDb(idx).em;
            src = sprintf('soil_database %s', key);
        case {'concrete_M25', 'concrete_M30', 'concrete_paver', ...
              'steel_mild_lid', 'foam_xps', 'air'}
            idx = find(strcmp({matDb.key}, key), 1);
            if isempty(idx)
                error('export_full_pit_865_config:material', ...
                    'Material key "%s" not in material_database.', key);
            end
            m = matDb(idx).em;
            src = sprintf('material_database %s', key);
        case {'steel_Fe500D', 'ptfe'}
            error('export_full_pit_865_config:material', ...
                ['Volume "%s" is present but rebar/PTFE are meant to be ' ...
                 'omitted in Tier C. The mesh and the config disagree.'], key);
        otherwise
            error('export_full_pit_865_config:material', ...
                ['Unknown volume key "%s". Refusing to guess a material; ' ...
                 'a wrong value here silently invalidates the result.'], key);
    end

    epsr = m.epsilon_r;
    sigma = m.conductivity;
    mur = m.relative_mu;
end

function [c, roles] = probe_centres(ground_z, D, airTop, cfg)
% Derived from the case geometry, never hardcoded, and clamped inside the
% domain so Palace cannot reject a probe outside the mesh.
%
% `roles` is returned and written into the sidecar so the analyzer can label
% probes by ROLE rather than by index: when the below-ground probe is omitted
% (shallow positions), every later index shifts, so index-based labelling
% would silently mis-assign the penetration probes.

    x = 0.300;  y = 0.225;
    top = domain_top(cfg);
    lim = top - 0.020;

    z = [];  roles = {};

    if ground_z > 0.12 && ground_z - 0.100 < lim
        z(end+1) = ground_z - 0.100;  roles{end+1} = 'below_ground';
    end
    if ground_z + 0.020 < lim
        z(end+1) = ground_z + 0.020;  roles{end+1} = 'patch';
    end
    z(end+1) = D - 0.020;             roles{end+1} = 'ceiling';
    z(end+1) = D + 0.030;             roles{end+1} = 'opening';
    z(end+1) = airTop + 0.050;        roles{end+1} = 'above_lid';
    z(end+1) = airTop + 0.150;        roles{end+1} = 'above_lid_high';

    keep = z > 0 & z < lim;
    z = z(keep);  roles = roles(keep);

    c = [repmat(x, numel(z), 1), repmat(y, numel(z), 1), z(:)];

    % One lateral offset above the lid, to show the field is not a single ray.
    zl = min(airTop + 0.150, lim);
    c(end+1, :) = [x + 0.150, y, zl];
    roles{end+1} = 'above_lid_lateral';
end

function top = domain_top(cfg)
    e = cfg.expect;
    top = cfg.floor.thickness + e.external_z;
end
