% R1_config.m
% Residential inspection pit. Project internal dimension 600 x 450 x 500 mm.
%
% Dimensional provenance: plan dimensions are consistent with the scale of
% published small inspection chambers (CPWD DSR 2023 item 19.30.1.1 describes
% a 455 x 610 mm chamber, 450 mm deep). The 600 x 450 x 500 mm combination is
% the project's selected research geometry, not a copy of that item.
%
% Wall, floor and roof thicknesses, the roof opening and the reinforcement
% layout are provisional modelling assumptions. They have not been
% structurally checked.

function cfg = R1_config()

    cfg = struct();
    cfg.id    = 'R1';
    cfg.label = 'Residential inspection pit';

    cfg.cavity.internal_mm = [600 450 500];

    cfg.wall.thickness_mm  = 150;
    cfg.floor.thickness_mm = 150;

    cfg.roof.type         = 'rcc';
    cfg.roof.thickness_mm = 150;
    cfg.roof.variant      = 'default';

    % Opening and cover are separate parameters by design. No cover size has
    % been established for this pit, so the opening is a project assumption.
    cfg.roof.opening.offset_mm = [100 100];
    cfg.roof.opening.size_mm   = [400 250];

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
             'Scale consistent with published small inspection chambers; 600x450x500 is project-selected.'), ...
        prov('wall.thickness_mm', 'assumption', 'low', ...
             'Project modelling default for the initial model. Not a structural requirement.'), ...
        prov('floor.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.opening.size_mm', 'assumption', 'low', ...
             'Project assumption; opening and cover sizes are not established for this pit.'), ...
        prov('cover.thickness_mm', 'published', 'low', ...
             '75 mm precast RCC cover precedent for chambers up to 600x600 mm (DCSEM PHE 2023). Applicability to this roof is unverified.'), ...
        prov('cover.clearance_mm', 'assumption', 'low', ...
             'Seating clearance for modelling only; lid frame geometry unresolved.'), ...
        prov('reinforcement', 'assumption', 'none', ...
             'Provisional layout from earlier planning. Not structurally checked and not a fabrication instruction.'), ...
        prov('soil.side_margin_mm', 'assumption', 'low', ...
             'Initial domain extent. Final size must follow simulation-domain convergence checks.'), ...
        prov('materials.concrete', 'assumption', 'low', ...
             'M25 is a modelling default. EM values are earlier estimates, not measurements.') ...
    ];
end

function p = prov(field, source, confidence, notes)
    p.field = field;
    p.source = source;
    p.confidence = confidence;
    p.status = 'provisional';
    if strcmp(source, 'assumption')
        p.status = 'provisional';
    end
    p.notes = notes;
end
