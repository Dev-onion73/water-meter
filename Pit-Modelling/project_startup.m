% project_startup.m
% Adds the project folders to the MATLAB path and sets headless-safe defaults.
% Called explicitly by scripts/run_matlab.sh. Deliberately not named startup.m
% so MATLAB's automatic startup-file search cannot run it twice.

function project_startup()

    % MATLAB's system() cannot spawn anything in this container when SHELL is a
    % bare name ("bash" instead of "/bin/bash"): every call returns status 127.
    % Guard it here so any MATLAB-driven solver call works.
    shell = getenv('SHELL');
    if isempty(shell) || shell(1) ~= '/'
        setenv('SHELL', '/bin/bash');
    end

    root = fileparts(mfilename('fullpath'));

    folders = {
        root
        fullfile(root, 'configuration')
        fullfile(root, 'geometry')
        fullfile(root, 'assembly')
        fullfile(root, 'validation')
        fullfile(root, 'analysis')
        fullfile(root, 'visualization')
        fullfile(root, 'simulation_preparation')
        fullfile(root, 'scripts')
    };

    for k = 1:numel(folders)
        if exist(folders{k}, 'dir')
            addpath(folders{k});
        end
    end

    % Figures are written with exportgraphics, never displayed.
    set(0, 'DefaultFigureVisible', 'off');
    set(0, 'DefaultAxesFontSize', 9);
    set(0, 'DefaultAxesTickDir', 'out');

    format short g

    fprintf('project_startup: MATLAB %s, project root %s\n', ...
        version('-release'), root);
end
