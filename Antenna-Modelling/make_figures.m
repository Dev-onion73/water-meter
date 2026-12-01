% make_figures.m
% Regenerate figures from saved results without re-solving.
%
%   make_figures()                    % every candidate found in results/designs
%   make_figures({'A0','A1'})

function make_figures(ids)

    cfg = project_config();
    files = dir(fullfile(cfg.paths.designs, '*.mat'));

    if nargin < 1 || isempty(ids)
        ids = cell(1, numel(files));
        for k = 1:numel(files)
            [~, ids{k}] = fileparts(files(k).name);
        end
    end

    models = {};
    for k = 1:numel(ids)
        path = fullfile(cfg.paths.designs, [ids{k} '.mat']);
        if ~exist(path, 'file')
            fprintf('  missing design: %s\n', ids{k});
            continue;
        end

        S = load(path);
        metrics = pattern_metrics(S.ant, cfg);
        sw = S.sw;
        ant = S.ant;
        info = S.info;
        model = struct('id', ids{k}, 'sweep', sw, 'metrics', metrics, ...
            'ant', S.ant, 'info', S.info);

        accept = struct();
        if isfield(S, 'accept')
            accept = S.accept;
            model.accept = accept;
        end

        save(path, 'ant', 'info', 'sw', 'metrics', 'accept', '-v7');

        plot_candidate(model, cfg);
        models{end+1} = model; %#ok<AGROW>
    end

    if numel(models) > 1
        plot_comparison(models, fullfile(cfg.paths.figures, 'S1_comparison'), cfg);
        fprintf('  figures: S1_comparison\n');
    end
end
