% plot_s11.m
% Return loss across the sweep with the band and the -10 dB criterion marked.

function fig = plot_s11(sw, label, basePath, cfg, threshold)

    if nargin < 4
        cfg = project_config();
    end
    if nargin < 5 || isempty(threshold)
        threshold = cfg.accept.s11_db;
    end

    fig = figure('Name', sprintf('%s S11', label), 'Color', 'w', ...
        'Visible', 'off', 'Position', [100 100 900 560]);
    ax = axes(fig);
    hold(ax, 'on');

    plot(ax, sw.frequencies / 1e6, sw.s11_db, 'LineWidth', 1.6, ...
        'Color', [0.10 0.35 0.75]);

    yline(ax, threshold, '--', 'Color', [0.75 0.15 0.15], ...
        'LineWidth', 1.0, 'Label', sprintf('%.1f dB', threshold));

    for f = cfg.frequencies
        xline(ax, f / 1e6, ':', 'Color', [0.4 0.4 0.4]);
    end

    grid(ax, 'on');
    xlabel(ax, 'Frequency (MHz)');
    ylabel(ax, 'S11 (dB)');
    ylim(ax, [min(-22, min(sw.s11_db) - 4), 0]);
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');

    title(ax, sprintf('%s - S11, minimum %.2f dB at %.1f MHz', ...
        label, sw.min_s11_db, sw.min_s11_hz / 1e6), ...
        'Interpreter', 'none', 'Color', 'k');

    if nargin >= 3 && ~isempty(basePath)
        save_figure(fig, basePath, cfg);
    end
end
