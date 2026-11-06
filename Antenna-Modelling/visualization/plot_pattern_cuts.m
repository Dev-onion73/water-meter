% plot_pattern_cuts.m
% Principal-plane gain cuts at the design frequency.

function fig = plot_pattern_cuts(metrics, label, basePath, cfg)

    if nargin < 4
        cfg = project_config();
    end

    fig = figure('Name', sprintf('%s cuts', label), 'Color', 'w', ...
        'Visible', 'off', 'Position', [100 100 950 600]);
    ax = axes(fig);
    hold(ax, 'on');

    el = metrics.el;
    plot(ax, el, metrics.cut_phi0, 'LineWidth', 1.6, 'DisplayName', 'azimuth 0 deg');
    plot(ax, el, metrics.cut_phi90, 'LineWidth', 1.6, 'DisplayName', 'azimuth 90 deg');

    yline(ax, metrics.peak_gain_dbi - 3, ':', 'Color', [0.5 0.5 0.5], ...
        'HandleVisibility', 'off');

    grid(ax, 'on');
    xlabel(ax, 'Elevation (deg)');
    ylabel(ax, 'Gain (dBi)');
    xlim(ax, [min(el) max(el)]);
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    lg = legend(ax, 'Location', 'southoutside', 'Orientation', 'horizontal');
    set(lg, 'Color', 'w', 'TextColor', 'k', 'EdgeColor', [0.3 0.3 0.3]);

    title(ax, sprintf('%s - pattern cuts, peak %.2f dBi, HPBW %.0f deg', ...
        label, metrics.peak_gain_dbi, metrics.hpbw_deg), ...
        'Interpreter', 'none', 'Color', 'k');

    if nargin >= 3 && ~isempty(basePath)
        save_figure(fig, basePath, cfg);
    end
end
