% project_config.m
% Shared paths, tolerances and constants for the pit-modelling workflow.
%
% Lengths are metres everywhere outside the per-pit configuration files, which
% are authored in millimetres and converted once by pit_config().

function cfg = project_config()

    % This file lives in configuration/, so the project root is one level up.
    root = fileparts(fileparts(mfilename('fullpath')));

    p.root            = root;
    p.configuration   = fullfile(root, 'configuration');
    p.geometry        = fullfile(root, 'geometry');
    p.assembly        = fullfile(root, 'assembly');
    p.validation      = fullfile(root, 'validation');
    p.analysis        = fullfile(root, 'analysis');
    p.visualization   = fullfile(root, 'visualization');
    p.preparation     = fullfile(root, 'simulation_preparation');
    p.results         = fullfile(root, 'results');
    p.models          = fullfile(p.results, 'models');
    p.figures         = fullfile(p.results, 'figures');
    p.reports         = fullfile(p.results, 'reports');
    p.stl             = fullfile(p.results, 'stl');
    p.material_data   = fullfile(p.results, 'material_data');
    p.docs            = fullfile(root, 'docs');

    cfg.paths = p;

    % Numerical tolerances. Length tolerances are absolute metres; volume
    % tolerances are relative.
    cfg.tol.length_abs    = 1e-9;
    cfg.tol.overlap_abs   = 1e-6;
    cfg.tol.gap_abs       = 1e-6;
    cfg.tol.volume_rel    = 1e-9;
    cfg.tol.area_rel      = 1e-9;

    % Reference frequency for the electromagnetic material database. The
    % project targets the Indian de-licensed 865-867 MHz band.
    cfg.em.frequency_hz = 868e6;
    cfg.em.band         = [865e6 867e6];

    cfg.units.geometry  = 'm';
    cfg.units.config    = 'mm';

    % Figure export settings.
    cfg.figure.dpi      = 200;
    cfg.figure.visible  = 'off';

    cfg.archetypes = {'R1', 'R2', 'A1', 'I1'};
    cfg.soils      = {'S1', 'S2', 'S3'};
end
