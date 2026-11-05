% run_r2_roof_sweep.m
% R2 roof variants against one soil scenario, so the lid assembly can be
% compared without expanding the base 12-case matrix.
%
%   run_r2_roof_sweep()          % soil S2
%   run_r2_roof_sweep('S3')
%
% Quiet by default: one line per variant with its outcome and runtime.

function results = run_r2_roof_sweep(soilId, opts)

    if nargin < 1 || isempty(soilId)
        soilId = 'S2';
    end
    if nargin < 2
        opts = struct();
    end
    if ~isfield(opts, 'verbose')
        opts.verbose = false;
    end

    variants = {'R2-01', 'R2-04'};
    tAll = tic;

    results = struct('name', {}, 'status', {}, 'message', {}, 'seconds', {});

    for k = 1:numel(variants)
        opts.variant = variants{k};

        try
            model = run_pit('R2', soilId, opts);
            results(end+1).name = model.name; %#ok<AGROW>
            results(end).status = model.validation.status;
            results(end).message = '';
            results(end).seconds = model.elapsed_s;
        catch err
            name = sprintf('%s-%s', variants{k}, soilId);
            results(end+1).name = name; %#ok<AGROW>
            results(end).status = 'ERROR';
            results(end).message = err.message;
            results(end).seconds = NaN;
            fprintf('\n*** %s failed: %s\n', name, err.message);
        end
    end

    fprintf('\n===== R2 roof sweep (soil %s) =====\n', soilId);

    for k = 1:numel(results)
        fprintf('  %-16s %-6s %7.1f s  %s\n', results(k).name, ...
            results(k).status, results(k).seconds, results(k).message);
    end

    nPass = sum(strcmp({results.status}, 'PASS'));
    fprintf('  %d of %d variants passed in %.1f s\n', ...
        nPass, numel(results), toc(tAll));

    if any(strcmp({results.status}, 'ERROR'))
        error('run_r2_roof_sweep:incomplete', 'One or more variants failed.');
    end
end
