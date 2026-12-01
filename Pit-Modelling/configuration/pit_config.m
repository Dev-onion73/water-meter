% pit_config.m
% Loads one pit archetype configuration and normalizes it to SI metres.
%
%   mcfg = pit_config('R1')              % defaults to soil S2, concrete std
%   mcfg = pit_config('R2', 'S3')
%   mcfg = pit_config('R2', 'S2', struct('variant', 'R2-02'))
%   mcfg = pit_config('R2', 'S2', struct('concrete', 'wet'))
%
% The per-archetype files are authored in millimetres because that is how the
% construction dimensions are documented. Everything downstream of this
% function works in metres only, so no geometry code has to reason about units.

function mcfg = pit_config(pitId, soilId, opts)

    if nargin < 1 || isempty(pitId)
        error('pit_config:pitId', 'A pit id is required (R1, R2, A1, I1).');
    end
    if nargin < 2 || isempty(soilId)
        soilId = 'S2';
    end
    if nargin < 3 || isempty(opts)
        opts = struct();
    end

    pitId  = upper(char(pitId));
    soilId = upper(char(soilId));

    if ~any(strcmp(pitId, {'R1', 'R2', 'A1', 'I1'}))
        error('pit_config:pitId', 'Unknown pit id "%s".', pitId);
    end

    soils = soil_database(option_case(opts, 'surround_concrete'));
    soilIdx = find(strcmp({soils.key}, soilId), 1);
    if isempty(soilIdx)
        error('pit_config:soilId', 'Unknown soil id "%s".', soilId);
    end

    raw = feval([pitId '_config']);

    if isfield(opts, 'variant') && ~isempty(opts.variant)
        raw.roof.variant = char(opts.variant);
    end

    mcfg = normalize(raw);

    if isfield(opts, 'metal_lid') && ~isempty(opts.metal_lid) && logical(opts.metal_lid)
        mcfg = apply_metal_lid(mcfg);
    end

    mcfg.soil_domain = mcfg.soil;
    mcfg.soil = soil_as_material(soils(soilIdx));
    mcfg.soil_key = soils(soilIdx).key;
    mcfg.soil_scenario = soils(soilIdx).scenario;
    mcfg.surround_concrete_case = option_case(opts, 'surround_concrete');
    mcfg.concrete_case = option_case(opts, 'pit_concrete');
    mcfg.material_db = material_database(mcfg.concrete_case);
    cdb = concrete_database();
    cidx = find(strcmp({cdb.key}, concrete_key(mcfg.concrete_case)), 1);
    mcfg.concrete_profile = cdb(cidx).profile;
    mcfg.expect = expectations(mcfg);
end

function m = apply_metal_lid(m)

    m.cover.material = 'steel_mild_lid';

    if strcmp(m.roof.type, 'assembly')
        m.roof.variant = 'R2-04-metal';
        m.roof.paver.thickness = 0;
        m.roof.paver.coverage = 'none';
        m.roof.lid_base_thickness = 0;
    else
        m.cover.thickness = 0.006;
        m.cover.clearance = 0.002;
        m.cover.position = 'flush';
        m.cover.panels = 1;
        m.mm.cover.thickness_mm = 6;
        m.mm.cover.clearance_mm = 2;
    end

    p.field = 'metal_lid';
    p.source = 'assumption';
    p.confidence = 'medium';
    p.status = 'provisional';
    p.notes = '6 mm mild steel lid with 2 mm seating clearance; R2-04 paver layer removed.';
    m.provenance(end+1) = p;
end

function k = concrete_key(c)

    switch lower(char(c))
        case {'dry', 'c-d'}, k = 'C-D';
        case {'std', 'c-n'}, k = 'C-N';
        case {'wet', 'c-w'}, k = 'C-W';
        otherwise
            error('pit_config:concrete', 'Unknown concrete case "%s".', c);
    end
end

function c = option_case(opts, field)
% Case for one concrete role. New independent fields fall back to the
% legacy opts.concrete, then to std, preserving existing callers.
    if isfield(opts, field) && ~isempty(opts.(field))
        c = lower(char(opts.(field)));
    elseif isfield(opts, 'concrete') && ~isempty(opts.concrete)
        c = lower(char(opts.concrete));
    else
        c = 'std';
    end

    switch c
        case {'dry', 'c-d'}, c = 'dry';
        case {'std', 'c-n'}, c = 'std';
        case {'wet', 'c-w'}, c = 'wet';
        otherwise
            error('pit_config:concrete', 'Unknown concrete case "%s".', c);
    end
end

function m = soil_as_material(s)

    m.key = s.key;
    m.name = s.name;
    m.construction.spec = ['Generic ' lower(s.scenario) ...
        ' scenario. Not a measured sample from any test site.'];
    m.em = s.em;
    m.provenance = s.provenance;
end

function m = normalize(raw)

    s = 1e-3;   % mm -> m

    m = struct();
    m.id    = raw.id;
    m.label = raw.label;
    m.mm    = raw;              % original millimetre configuration, for reports

    m.cavity.internal = raw.cavity.internal_mm * s;
    m.cavity.volume   = prod(m.cavity.internal);
    m.cavity.origin   = [0 0 0];

    m.wall.thickness  = raw.wall.thickness_mm * s;
    m.floor.thickness = raw.floor.thickness_mm * s;

    m.roof.type    = raw.roof.type;
    m.roof.variant = raw.roof.variant;
    if isfield(raw.roof, 'thickness_mm')
        m.roof.thickness = raw.roof.thickness_mm * s;
    else
        m.roof.thickness = 0;
    end

    m.roof.opening.offset = raw.roof.opening.offset_mm * s;
    m.roof.opening.size   = raw.roof.opening.size_mm * s;

    m.cover.thickness = raw.cover.thickness_mm * s;
    m.cover.clearance = raw.cover.clearance_mm * s;
    m.cover.position  = raw.cover.position;
    m.cover.panels    = raw.cover.panels;

    m.reinforcement = raw.reinforcement;
    m.reinforcement.cover = raw.reinforcement.cover_mm * s;
    m.reinforcement.roof.diameter  = raw.reinforcement.roof.diameter_mm * s;
    m.reinforcement.roof.spacing   = raw.reinforcement.roof.spacing_mm * s;
    m.reinforcement.wall.diameter  = raw.reinforcement.wall.diameter_mm * s;
    m.reinforcement.wall.spacing   = raw.reinforcement.wall.spacing_mm * s;
    m.reinforcement.floor.diameter = raw.reinforcement.floor.diameter_mm * s;
    m.reinforcement.floor.spacing  = raw.reinforcement.floor.spacing_mm * s;

    m.soil.side_margin   = raw.soil.side_margin_mm * s;
    m.soil.bottom_margin = raw.soil.bottom_margin_mm * s;
    m.soil.top_margin    = raw.soil.top_margin_mm * s;

    m.materials = raw.materials;

    m.provenance = raw.provenance;

    if strcmp(m.roof.type, 'assembly')
        if ~isfield(raw.roof, 'strip')
            error('pit_config:roof', 'Assembly roof requires strip parameters.');
        end
        m.roof.strip.thickness = raw.roof.strip.thickness_mm * s;
        m.roof.strip.width     = raw.roof.strip.width_mm * s;

        m.roof.plate.thickness = raw.roof.plate.thickness_mm * s;
        m.roof.plate.material  = raw.roof.plate.material;
        m.roof.plate.flush     = raw.roof.plate.flush;

        m.roof.paver.thickness = raw.roof.paver.thickness_mm * s;
        m.roof.paver.material  = raw.roof.paver.material;
        m.roof.paver.coverage  = raw.roof.paver.coverage;

        m.roof.lid_base_thickness = raw.roof.lid_base_thickness_mm * s;
    end

    % R2 has no roof slab spanning the walls: the walls themselves rise to the
    % level of the roof concrete and metal lid, forming the sill the lid sits
    % in. Other archetypes roof over the wall line and keep D-height walls.
    if strcmp(m.roof.type, 'assembly')
        m.wall.height = m.cavity.internal(3) + m.roof.strip.thickness;
    else
        m.wall.height = m.cavity.internal(3);
    end
end

function e = expectations(m)

    L = m.cavity.internal(1);
    W = m.cavity.internal(2);
    D = m.cavity.internal(3);

    e.cavity_volume = L * W * D;

    e.external_x = L + 2 * m.wall.thickness;
    e.external_y = W + 2 * m.wall.thickness;

    if strcmp(m.roof.type, 'assembly')
        % The roof assembly occupies one assembly level above the cavity roof,
        % bounded by the raised walls. Pavers sit on top of everything.
        e.roof_height = m.roof.strip.thickness;
        e.paver_height = paver_height(m);
    else
        e.roof_height = m.roof.thickness;
        e.paver_height = 0;
    end

    e.top_z = max(m.wall.height, D + e.roof_height) + e.paver_height;
    e.external_z = m.floor.thickness + e.top_z;

    e.structure_min = [-m.wall.thickness, -m.wall.thickness, -m.floor.thickness];
    e.structure_max = [L + m.wall.thickness, W + m.wall.thickness, e.top_z];

    e.external_envelope = [e.external_x, e.external_y, e.external_z];

    % Interior open region used by the intrusion test.
    e.cavity_bounds = [0 0 0; L W D];
end

function h = paver_height(m)

    h = 0;

    if strcmp(m.roof.type, 'assembly')
        h = m.roof.paver.thickness;
    end
end
