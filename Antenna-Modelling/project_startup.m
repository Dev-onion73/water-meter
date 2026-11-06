% project_startup.m
% Adds the antenna project folders to the MATLAB path and sets headless-safe
% defaults. Deliberately not named startup.m so MATLAB's automatic startup-file
% search cannot run it twice.

function project_startup()

    % MATLAB's system() cannot spawn anything in this container when SHELL is a
    % bare name ("bash" instead of "/bin/bash"): every call returns status 127.
    shell = getenv('SHELL');
    if isempty(shell) || shell(1) ~= '/'
        setenv('SHELL', '/bin/bash');
    end

    root = fileparts(mfilename('fullpath'));

    folders = {
        root
        fullfile(root, 'configuration')
        fullfile(root, 'design')
        fullfile(root, 'analysis')
        fullfile(root, 'visualization')
        fullfile(root, 'reporting')
        fullfile(root, 'scripts')
    };

    for k = 1:numel(folders)
        if exist(folders{k}, 'dir')
            addpath(folders{k});
        end
    end

    set(0, 'DefaultFigureVisible', 'off');
    set(0, 'DefaultAxesFontSize', 9);

    format short g

    fprintf('project_startup: MATLAB %s, antenna root %s\n', ...
        version('-release'), root);
end
