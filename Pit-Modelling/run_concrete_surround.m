% run_concrete_surround.m
% The four pits embedded in a fully concrete surround instead of soil.
%
%   results = run_concrete_surround()
%   results = run_concrete_surround(struct('plot', false))
%
% The surrounding domain keeps the same geometry and margins as the soil cases;
% only the medium changes. Quiet by default: one line per case with outcome and
% runtime.

function results = run_concrete_surround(opts)

    if nargin < 1
        opts = struct();
    end
    if ~isfield(opts, 'verbose')
        opts.verbose = false;
    end

    cfg = project_config();
    tAll = tic;

    results = struct('name', {}, 'status', {}, 'message', {}, 'seconds', {});

    for k = 1:numel(cfg.archetypes)
        try
            model = run_pit(cfg.archetypes{k}, 'C1', opts);
            results(end+1).name = model.name; %#ok<AGROW>
            results(end).status = model.validation.status;
            results(end).message = '';
            results(end).seconds = model.elapsed_s;
        catch err
            name = sprintf('%s-C1', cfg.archetypes{k});
            results(end+1).name = name; %#ok<AGROW>
            results(end).status = 'ERROR';
            results(end).message = err.message;
            results(end).seconds = NaN;
            fprintf('\n*** %s failed: %s\n', name, err.message);
        end
    end

    fprintf('\n===== concrete surround =====\n');

    for k = 1:numel(results)
        fprintf('  %-10s %-6s %7.1f s  %s\n', results(k).name, ...
            results(k).status, results(k).seconds, results(k).message);
    end

    nPass = sum(strcmp({results.status}, 'PASS'));
    fprintf('  %d of %d cases passed in %.1f s\n', ...
        nPass, numel(results), toc(tAll));

    if any(strcmp({results.status}, 'ERROR'))
        error('run_concrete_surround:incomplete', 'One or more cases failed.');
    end
end
