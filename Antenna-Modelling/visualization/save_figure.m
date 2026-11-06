% save_figure.m
% Write a figure to PNG and PDF and close it. Figures are never displayed.

function save_figure(fig, basePath, cfg)

    if nargin < 3
        cfg = project_config();
    end

    if ~exist(fileparts(basePath), 'dir')
        mkdir(fileparts(basePath));
    end

    exportgraphics(fig, [basePath '.png'], 'Resolution', cfg.figure.dpi);
    exportgraphics(fig, [basePath '.pdf'], 'ContentType', 'image', ...
        'Resolution', cfg.figure.dpi);

    close(fig);
end
