% A1_config.m
% Agricultural / plantation pit. Project internal dimension 600 x 600 x 600 mm.
%
% Dimensional provenance: the DCSEM Specification for Public Health Engineering
% Works (December 2023) schedule includes 600 x 600 mm valve chambers at 300,
% 450 and 600 mm depth. That is a valve-chamber precedent, not an agricultural
% pit specification; it is used only to place the geometry at a realistic scale.
%
% The DCSEM chambers are brick masonry. This project models reinforced
% concrete, so the DCSEM construction details are not substituted here.

function cfg = A1_config()

    cfg = struct();
    cfg.id    = 'A1';
    cfg.label = 'Agricultural / plantation pit';

    cfg.cavity.internal_mm = [600 600 600];

    cfg.wall.thickness_mm  = 150;
    cfg.floor.thickness_mm = 150;

    cfg.roof.type         = 'rcc';
    cfg.roof.thickness_mm = 150;
    cfg.roof.variant      = 'default';

    cfg.roof.opening.offset_mm = [100 100];
    cfg.roof.opening.size_mm   = [400 400];

    cfg.cover.thickness_mm = 75;
    cfg.cover.clearance_mm = 2;
    cfg.cover.position     = 'flush';
    cfg.cover.panels       = 1;

    cfg.reinforcement.enabled   = true;
    cfg.reinforcement.grade     = 'Fe500D';
    cfg.reinforcement.cover_mm  = 40;
    cfg.reinforcement.roof  = struct('diameter_mm', 8,  'spacing_mm', 150, 'layers', 'both');
    cfg.reinforcement.wall  = struct('diameter_mm', 8,  'spacing_mm', 150, 'faces',  'both');
    cfg.reinforcement.floor = struct('diameter_mm', 8,  'spacing_mm', 150, 'layers', 'bottom');

    cfg.soil.side_margin_mm   = 600;
    cfg.soil.bottom_margin_mm = 300;
    cfg.soil.top_margin_mm    = 0;

    cfg.materials.concrete = 'concrete_M25';
    cfg.materials.cover    = 'concrete_M30';
    cfg.materials.steel    = 'steel_Fe500D';
    cfg.materials.air      = 'air';

    cfg.provenance = [ ...
        prov('cavity.internal_mm', 'published', 'medium', ...
             '600 x 600 x 600 mm valve-chamber precedent (DCSEM PHE 2023). Used as a scale precedent only.'), ...
        prov('wall.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('floor.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.opening.size_mm', 'assumption', 'low', ...
             'Project assumption; no cover size has been established for this pit.'), ...
        prov('cover.thickness_mm', 'published', 'low', ...
             '75 mm precast RCC cover precedent for chambers up to 600x600 mm (DCSEM PHE 2023).'), ...
        prov('reinforcement', 'assumption', 'none', ...
             'Provisional layout from earlier planning. Not structurally checked.'), ...
        prov('materials.concrete', 'assumption', 'low', ...
             'M25 is a modelling default. EM values are earlier estimates, not measurements.') ...
    ];
end

function p = prov(field, source, confidence, notes)
    p.field = field;
    p.source = source;
    p.confidence = confidence;
    p.status = 'provisional';
    p.notes = notes;
end
