% I1_config.m
% Industrial pit. Project internal dimension 1500 x 1500 x 1500 mm.
%
% Dimensional provenance: this is a project-defined enlarged experimental
% geometry informed by larger utility chamber precedents (DCSEM 1.0 x 1.0 and
% 1.2 x 1.2 m valve chambers; CPWD 1400 x 900 mm arched manholes and 1500 mm
% circular manholes). It must not be described as a nationally prescribed
% industrial inspection-pit size.
%
% DCSEM separates covers for chambers larger than 1000 x 1000 mm, specifying
% segmented RCC covers with lifting hooks and a galvanised MS angle frame. The
% segmented arrangement is recorded as a documented gap, not modelled here.

function cfg = I1_config()

    cfg = struct();
    cfg.id    = 'I1';
    cfg.label = 'Industrial pit';

    cfg.cavity.internal_mm = [1500 1500 1500];

    cfg.wall.thickness_mm  = 200;
    cfg.floor.thickness_mm = 200;

    cfg.roof.type         = 'rcc';
    cfg.roof.thickness_mm = 200;
    cfg.roof.variant      = 'default';

    cfg.roof.opening.offset_mm = [150 150];
    cfg.roof.opening.size_mm   = [1200 1200];

    cfg.cover.thickness_mm = 100;
    cfg.cover.clearance_mm = 3;
    cfg.cover.position     = 'flush';
    cfg.cover.panels       = 1;

    cfg.reinforcement.enabled   = true;
    cfg.reinforcement.grade     = 'Fe500D';
    cfg.reinforcement.cover_mm  = 40;
    cfg.reinforcement.roof  = struct('diameter_mm', 10, 'spacing_mm', 150, 'layers', 'both');
    cfg.reinforcement.wall  = struct('diameter_mm', 10, 'spacing_mm', 150, 'faces',  'both');
    cfg.reinforcement.floor = struct('diameter_mm', 10, 'spacing_mm', 150, 'layers', 'bottom');

    cfg.soil.side_margin_mm   = 800;
    cfg.soil.bottom_margin_mm = 400;
    cfg.soil.top_margin_mm    = 0;

    cfg.materials.concrete = 'concrete_M25';
    cfg.materials.cover    = 'concrete_M30';
    cfg.materials.steel    = 'steel_Fe500D';
    cfg.materials.air      = 'air';

    cfg.provenance = [ ...
        prov('cavity.internal_mm', 'project', 'medium', ...
             'Project-defined enlarged geometry informed by larger chamber precedents. Not a prescribed industrial pit size.'), ...
        prov('wall.thickness_mm', 'assumption', 'low', ...
             'Project modelling default; 200 mm chosen for the industrial scale. Not a structural requirement.'), ...
        prov('floor.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.opening.size_mm', 'assumption', 'low', ...
             'Project assumption; opening and cover sizes are not established for this pit.'), ...
        prov('cover.thickness_mm', 'assumption', 'low', ...
             'No published cover precedent applies at this span; 100 mm is a modelling assumption.'), ...
        prov('cover.panels', 'unresolved', 'none', ...
             'DCSEM specifies segmented RCC covers for chambers above 1000x1000 mm. A single panel is modelled; segmentation is a documented gap.'), ...
        prov('cover.frame', 'unresolved', 'none', ...
             'Galvanised MS angle frame specified by DCSEM for larger covers is not modelled.'), ...
        prov('reinforcement', 'assumption', 'none', ...
             'Provisional 10 mm @ 150 mm layout from earlier planning. Not structurally checked.'), ...
        prov('materials.concrete', 'assumption', 'low', ...
             'M25 is a modelling default. EM values are earlier estimates, not measurements.') ...
    ];
end

function p = prov(field, source, confidence, notes)
    p.field = field;
    p.source = source;
    p.confidence = confidence;
    if strcmp(source, 'unresolved')
        p.status = 'unresolved';
    else
        p.status = 'provisional';
    end
    p.notes = notes;
end
