% plot_candidate.m
% All per-candidate figures from data already in memory.

function plot_candidate(model, cfg)

    if nargin < 2
        cfg = project_config();
    end

    id = model.id;
    figDir = cfg.paths.figures;

    info = struct('label', '');
    if isfield(model, 'info') && isstruct(model.info)
        info = model.info;
    end

    threshold = [];
    if isfield(model, 'accept') && isfield(model.accept, 's11_limit_db')
        threshold = model.accept.s11_limit_db;
    end

    plot_s11(model.sweep, id, fullfile(figDir, [id '_s11']), cfg, threshold);
    plot_pattern_cuts(model.metrics, id, fullfile(figDir, [id '_cuts']), cfg);
    plot_pattern_3d(model.metrics, id, fullfile(figDir, [id '_pattern3d']), cfg);

    if isfield(model, 'ant') && ~isempty(model.ant)
        plot_geometry(model.ant, info, id, fullfile(figDir, [id '_geometry']), cfg);
        plot_geometry3d(model.ant, info, id, fullfile(figDir, [id '_3d']), cfg);
    end

    fprintf('  figures: %s_{s11,cuts,pattern3d,geometry,3d}\n', id);
end
