% project_config.m
% Shared paths, frequencies and acceptance thresholds for the antenna project.

function cfg = project_config()

    root = fileparts(fileparts(mfilename('fullpath')));

    p.root       = root;
    p.config     = fullfile(root, 'configuration');
    p.design     = fullfile(root, 'design');
    p.analysis   = fullfile(root, 'analysis');
    p.viz        = fullfile(root, 'visualization');
    p.reporting  = fullfile(root, 'reporting');
    p.results    = fullfile(root, 'results');
    p.designs    = fullfile(p.results, 'designs');
    p.data       = fullfile(p.results, 'data');
    p.figures    = fullfile(p.results, 'figures');
    p.reports    = fullfile(p.results, 'reports');
    p.docs       = fullfile(root, 'docs');
    cfg.paths = p;

    % Band: Indian de-licensed 865-867 MHz. Design at the lower edge.
    cfg.f0        = 865e6;
    cfg.frequencies = [865e6, 866e6, 867e6];
    cfg.sweep     = linspace(840e6, 890e6, 21);
    cfg.sweep_span_hz = cfg.frequencies(end) - cfg.frequencies(1);

    % Substrate fixtures.
    cfg.substrate.fr4.thickness = 1.6e-3;
    cfg.substrate.fr4.epsilon_r = 4.8;
    cfg.substrate.fr4.loss_tangent = 0.026;
    cfg.substrate.ideal.thickness = 1.6e-3;
    cfg.substrate.ideal.epsilon_r = 4.8;
    cfg.substrate.ideal.loss_tangent = 0.0;

    % Thicker FR4 variant, to test whether bandwidth and efficiency improve.
    cfg.substrate.fr4_32.thickness = 3.2e-3;
    cfg.substrate.fr4_32.epsilon_r = 4.8;
    cfg.substrate.fr4_32.loss_tangent = 0.026;

    % Suspended patch: air gap instead of a solid laminate. The literature at
    % 868 MHz reaches 60-88 % efficiency this way on cheap FR4 carriers.
    cfg.substrate.air.thickness = 10.0e-3;
    cfg.substrate.air.epsilon_r = 1.0;
    cfg.substrate.air.loss_tangent = 0.0;

    % Fillings for the same 10 mm gap, to compare mechanical realisations.
    % Foam is a structural spacer, PTFE a solid low-loss insulator.
    cfg.substrate.foam.thickness = 10.0e-3;
    cfg.substrate.foam.epsilon_r = 1.05;
    cfg.substrate.foam.loss_tangent = 0.001;

    cfg.substrate.ptfe.thickness = 10.0e-3;
    cfg.substrate.ptfe.epsilon_r = 2.10;
    cfg.substrate.ptfe.loss_tangent = 0.0002;

    % Four nylon standoffs holding the patch off the ground, homogenised into
    % an effective medium because the toolbox cannot model discrete posts.
    % Posts: 4 x phi 5 mm x 10 mm tall, 3.7 % of the 158 x 100 mm patch area
    % -> volume fraction 0.005 -> eps_eff = 1 + 0.005*(3.7-1) = 1.0135.
    cfg.substrate.stands.thickness = 10.0e-3;
    cfg.substrate.stands.epsilon_r = 1.0135;
    cfg.substrate.stands.loss_tangent = 0.00037;

    % Standoff gap plus the 0.8 mm FR4 carrier the patch is actually printed
    % on, homogenised by series capacitance: eps = 10/(0.8/4.4 + 9.2/1) = 1.066,
    % tan_delta = 1.066*(0.8*0.02/4.4)/10 = 0.00039.
    cfg.substrate.carrier.thickness = 10.0e-3;
    cfg.substrate.carrier.epsilon_r = 1.066;
    cfg.substrate.carrier.loss_tangent = 0.00039;

    % Acceptance thresholds (S1).
    cfg.accept.s11_db        = -10;
    cfg.accept.bandwidth_hz  = 8.6e6;
    cfg.accept.eff_fr4       = 0.60;
    cfg.accept.eff_ideal     = 0.80;
    cfg.accept.axial_ratio_db = 3.0;

    cfg.figure.dpi = 200;
end
