% p0_diagnostic.m
% Environment verification for the pit-modelling workflow.
%
% Confirms which MATLAB geometry functions are actually callable, records the
% installed products, and checks that the modelling directory is writable.
% Writes results/reports/p0_environment.txt.
%
% The pit-modelling plan assumes base MATLAB only: no PDE Toolbox, no RF
% Toolbox. This script proves that assumption rather than trusting a licence
% test.

function p0_diagnostic()

    cfg = project_config();
    outFile = fullfile(cfg.paths.reports, 'p0_environment.txt');

    lines = {};
    lines{end+1} = '===== MATLAB VERSION =====';
    lines{end+1} = version;
    lines{end+1} = sprintf('Release: %s', version('-release'));
    lines{end+1} = sprintf('Computer: %s', computer);
    lines{end+1} = sprintf('Platform: %s', computer('arch'));
    lines{end+1} = '';

    lines{end+1} = '===== INSTALLED PRODUCTS =====';
    v = ver();
    for k = 1:numel(v)
        lines{end+1} = sprintf('%-45s %s', v(k).Name, v(k).Version);
    end
    lines{end+1} = '';

    required = {
        'patch'
        'triangulation'
        'delaunayTriangulation'
        'alphaShape'
        'polyshape'
        'stlwrite'
        'exportgraphics'
        'parfor'
    };

    lines{end+1} = '===== REQUIRED FUNCTIONS =====';
    missing = {};
    for k = 1:numel(required)
        p = which(required{k});
        if isempty(p)
            lines{end+1} = sprintf('%-26s MISSING', required{k});
            missing{end+1} = required{k}; %#ok<AGROW>
        else
            lines{end+1} = sprintf('%-26s %s', required{k}, p);
        end
    end
    lines{end+1} = '';

    optional = {'createpde', 'fegeometry', 'multicuboid', 'generateMesh', 'parpool'};
    lines{end+1} = '===== TOOLBOX-DEPENDENT FUNCTIONS (expected absent) =====';
    for k = 1:numel(optional)
        p = which(optional{k});
        if isempty(p)
            lines{end+1} = sprintf('%-26s absent', optional{k});
        else
            lines{end+1} = sprintf('%-26s %s', optional{k}, p);
        end
    end
    lines{end+1} = '';

    pdePresent = ~isempty(which('createpde'));
    rfPresent = ~isempty(which('rf'));
    lines{end+1} = '===== MODELLING LEVEL =====';
    if pdePresent
        lines{end+1} = 'PDE Toolbox geometry available: Level 2 possible.';
    else
        lines{end+1} = 'PDE Toolbox geometry NOT available: Level 1 base-MATLAB geometry only.';
    end
    lines{end+1} = sprintf('RF Toolbox present: %d', rfPresent);
    lines{end+1} = '';

    lines{end+1} = '===== WRITE ACCESS =====';
    probe = fullfile(cfg.paths.reports, '.p0_write_probe');
    try
        fid = fopen(probe, 'w');
        fprintf(fid, 'ok\n');
        fclose(fid);
        delete(probe);
        writable = true;
    catch
        writable = false;
    end
    lines{end+1} = sprintf('Project directory writable: %d', writable);
    lines{end+1} = sprintf('Project root: %s', cfg.paths.root);

    if ~isempty(missing)
        lines{end+1} = '';
        lines{end+1} = sprintf('BLOCKING: missing required functions: %s', strjoin(missing, ', '));
    end

    if ~exist(cfg.paths.reports, 'dir')
        mkdir(cfg.paths.reports);
    end
    fid = fopen(outFile, 'w');
    fprintf(fid, '%s\n', lines{:});
    fclose(fid);

    fprintf('%s\n', lines{:});
    fprintf('\nReport written to %s\n', outFile);

    if ~isempty(missing) || ~writable
        error('p0_diagnostic:failed', 'P0 verification failed; see %s', outFile);
    end
end
