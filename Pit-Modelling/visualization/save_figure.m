% save_figure.m
% Writes a figure to PNG and PDF and closes it. Figures are never displayed, so
% this works the same in -batch and interactively.

function save_figure(fig, basePath, cfg)

    if nargin < 3
        cfg = project_config();
    end

    exportgraphics(fig, [basePath '.png'], 'Resolution', cfg.figure.dpi);
    exportgraphics(fig, [basePath '.pdf'], ...
        'ContentType', 'image', 'Resolution', cfg.figure.dpi);

    close(fig);
end
