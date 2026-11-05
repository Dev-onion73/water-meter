% save_model.m
% Authoritative scene record for a case. Exported geometry is derived from this;
% the .mat file is the source of truth.

function path = save_model(scene, validation, cfg)

    if nargin < 3
        cfg = project_config();
    end

    if ~exist(cfg.paths.models, 'dir')
        mkdir(cfg.paths.models);
    end

    path = fullfile(cfg.paths.models, [case_name(scene) '.mat']);

    save(path, 'scene', 'validation', '-v7');
end
