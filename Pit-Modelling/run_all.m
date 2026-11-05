% run_all.m
% The 12-case environment matrix: four pits in three soil scenarios.
%
%   results = run_all()
%   results = run_all(struct('plot', false))
%
% Quiet by default: one line per case with its outcome and runtime.

function results = run_all(opts)

    if nargin < 1
        opts = struct();
    end
    if ~isfield(opts, 'verbose')
        opts.verbose = false;
    end

    cfg = project_config();
    tAll = tic;

    picks = cell(numel(cfg.archetypes) * numel(cfg.soils), 2);
    n = 0;

    for p = 1:numel(cfg.archetypes)
        for s = 1:numel(cfg.soils)
            n = n + 1;
            picks{n, 1} = cfg.archetypes{p};
            picks{n, 2} = cfg.soils{s};
        end
    end

    results = struct('name', {}, 'status', {}, 'message', {}, 'seconds', {});

    for k = 1:size(picks, 1)
        name = sprintf('%s-%s', picks{k, 1}, picks{k, 2});

        try
            model = run_pit(picks{k, 1}, picks{k, 2}, opts);
            results(end+1).name = model.name; %#ok<AGROW>
            results(end).status = model.validation.status;
            results(end).message = '';
            results(end).seconds = model.elapsed_s;
        catch err
            results(end+1).name = name; %#ok<AGROW>
            results(end).status = 'ERROR';
            results(end).message = err.message;
            results(end).seconds = NaN;
            fprintf('\n*** %s failed: %s\n', name, err.message);
        end
    end

    fprintf('\n===== environment matrix =====\n');

    for k = 1:numel(results)
        fprintf('  %-10s %-6s %7.1f s  %s\n', results(k).name, ...
            results(k).status, results(k).seconds, results(k).message);
    end

    nPass = sum(strcmp({results.status}, 'PASS'));
    nFail = numel(results) - nPass;

    fprintf('  %d of %d cases passed in %.1f s\n', ...
        nPass, numel(results), toc(tAll));

    if nFail > 0
        error('run_all:incomplete', '%d cases did not pass.', nFail);
    end
end
