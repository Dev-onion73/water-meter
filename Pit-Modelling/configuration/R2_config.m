% R2_config.m
% Residential / utility pit with the special metal access-lid roof assembly.
% Project internal dimension 1200 x 550 x 550 mm, retained from earlier design.
%
% No published specification prescribes this exact internal geometry; it is
% project-defined. The roof is not a standard RCC slab: it is a concrete strip
% plus a metal lid region plus a paver layer. Several details of that assembly
% are genuinely unresolved in the project specification and are carried here as
% parameters with status 'unresolved' rather than invented.

function cfg = R2_config()

    cfg = struct();
    cfg.id    = 'R2';
    cfg.label = 'Residential / utility pit (special roof)';

    cfg.cavity.internal_mm = [1200 550 550];

    cfg.wall.thickness_mm  = 150;
    cfg.floor.thickness_mm = 150;

    cfg.roof.type    = 'assembly';
    cfg.roof.variant = 'R2-04';

    % Roof footprint 1200 x 550 = metal lid region 1020 x 550 + concrete
    % strip 180 x 550. The strip sits at the same end as the internal origin.
    cfg.roof.opening.offset_mm = [180 0];
    cfg.roof.opening.size_mm   = [1020 550];

    cfg.roof.strip.thickness_mm = 150;   % project assumption
    cfg.roof.strip.width_mm     = 180;

    cfg.roof.plate.thickness_mm = 6;     % nominal
    cfg.roof.plate.material     = 'steel_mild_lid';
    cfg.roof.plate.flush        = true;

    cfg.roof.paver.thickness_mm = 60;
    cfg.roof.paver.material     = 'concrete_paver';
    cfg.roof.paver.coverage     = 'entire_roof';

    cfg.roof.lid_base_thickness_mm = 0;  % unresolved; no RCC lid modelled

    % No separate removable cover: the metal lid is the access cover.
    cfg.cover.thickness_mm = 0;
    cfg.cover.clearance_mm = 0;
    cfg.cover.position     = 'none';
    cfg.cover.panels       = 0;

    cfg.reinforcement.enabled   = true;
    cfg.reinforcement.grade     = 'Fe500D';
    cfg.reinforcement.cover_mm  = 40;
    cfg.reinforcement.roof  = struct('diameter_mm', 8, 'spacing_mm', 150, 'layers', 'both');
    cfg.reinforcement.wall  = struct('diameter_mm', 8, 'spacing_mm', 150, 'faces',  'both');
    cfg.reinforcement.floor = struct('diameter_mm', 8, 'spacing_mm', 150, 'layers', 'bottom');

    cfg.soil.side_margin_mm   = 600;
    cfg.soil.bottom_margin_mm = 300;
    cfg.soil.top_margin_mm    = 0;

    cfg.materials.concrete = 'concrete_M25';
    cfg.materials.cover    = 'concrete_M30';
    cfg.materials.steel    = 'steel_Fe500D';
    cfg.materials.air      = 'air';

    cfg.provenance = [ ...
        prov('cavity.internal_mm', 'project', 'medium', ...
             'Retained from earlier project design. No published specification prescribes this geometry.'), ...
        prov('wall.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('floor.thickness_mm', 'assumption', 'low', ...
             'Project modelling default. Not a structural requirement.'), ...
        prov('roof.opening.size_mm', 'project', 'medium', ...
             'Metal-lid region 1020 x 550 mm and concrete strip 180 x 550 mm from the project roof definition.'), ...
        prov('roof.strip.thickness_mm', 'assumption', 'low', ...
             'Strip thickness is not specified in the project roof definition; 150 mm assumed to match the wall thickness.'), ...
        prov('roof.plate.thickness_mm', 'assumption', 'none', ...
             '6 mm nominal plate thickness is a modelling assumption.'), ...
        prov('roof.plate.material', 'unresolved', 'none', ...
             'Plate alloy, support arrangement, fastening and anchoring are unresolved.'), ...
        prov('roof.paver.thickness_mm', 'project', 'medium', ...
             '60 mm decorative pavers covering the roof surface.'), ...
        prov('roof.paver.coverage', 'project', 'medium', ...
             'Pavers cover the entire top. In the open-aperture variant they are cut out exactly at the lid so the aperture is genuinely open; the complete assembly has no cutout.'), ...
        prov('wall.height', 'project', 'medium', ...
             'Walls rise to the roof concrete and metal lid surface level. The lid bears on the wall ring; there is no roof slab spanning the walls.'), ...
        prov('roof.paver.bedding', 'unresolved', 'none', ...
             'Bedding layer below the pavers, bonding and joint fill are unresolved and not modelled.'), ...
        prov('roof.lid_base_thickness_mm', 'unresolved', 'none', ...
             'Whether an RCC lid exists beneath the metal plate is unresolved; no lid base is modelled.'), ...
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
    if strcmp(source, 'unresolved')
        p.status = 'unresolved';
    else
        p.status = 'provisional';
    end
    p.notes = notes;
end
