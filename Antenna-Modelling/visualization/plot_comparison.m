% plot_comparison.m
% Candidate comparison: return loss overlay and a gain/efficiency summary.

function fig = plot_comparison(models, basePath, cfg)

    if nargin < 3
        cfg = project_config();
    end

    n = numel(models);
    ids = cellfun(@(m) m.id, models, 'UniformOutput', false);
    colors = lines(n);

    fig = figure('Name', 'S1 comparison', 'Color', 'w', 'Visible', 'off', ...
        'Position', [100 100 1100 780]);
    tl = tiledlayout(fig, 2, 1, 'TileSpacing', 'compact');

    % Top: S11 overlay
    ax1 = nexttile(tl);
    hold(ax1, 'on');
    h = gobjects(1, n);
    for k = 1:n
        h(k) = plot(ax1, models{k}.sweep.frequencies / 1e6, ...
            models{k}.sweep.s11_db, 'LineWidth', 1.5, 'Color', colors(k, :));
    end
    yline(ax1, cfg.accept.s11_db, '--', 'Color', [0.7 0.1 0.1], 'Label', '-10 dB');
    grid(ax1, 'on');
    xlabel(ax1, 'Frequency (MHz)');
    ylabel(ax1, 'S11 (dB)');
    set(ax1, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    lg = legend(ax1, h, ids, 'Location', 'eastoutside', 'Interpreter', 'none');
    set(lg, 'Color', 'w', 'TextColor', 'k', 'EdgeColor', [0.3 0.3 0.3]);
    title(ax1, 'Return loss', 'Interpreter', 'none', 'Color', 'k');

    % Bottom: gain bars, with efficiency written against each bar. A second
    % y-axis was misleading here: the line shape read like gain while the two
    % axes had unrelated ranges.
    ax2 = nexttile(tl);
    gains = cellfun(@(m) m.metrics.peak_gain_dbi, models);
    effs = cellfun(@(m) m.metrics.eff, models);

    b = bar(ax2, 1:n, gains, 0.45);
    b.FaceColor = [0.25 0.45 0.75];
    hold(ax2, 'on');
    yline(ax2, 0, '-', 'Color', [0.3 0.3 0.3], 'LineWidth', 0.8);

    span = max(abs(gains));
    span = max(span, 0.5);
    for k = 1:n
        if gains(k) >= 0
            y = gains(k) + 0.12 * span;
            va = 'bottom';
        else
            y = gains(k) - 0.12 * span;
            va = 'top';
        end
        text(ax2, k, y, sprintf('\\eta = %.1f %%', effs(k) * 100), ...
            'HorizontalAlignment', 'center', 'VerticalAlignment', va, ...
            'Color', 'k', 'FontSize', 9);
    end

    ylabel(ax2, 'Peak gain (dBi)');
    set(ax2, 'XTick', 1:n, 'XTickLabel', ids);
    set(ax2, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    ylim(ax2, [min(gains) - 0.6 * span, max(gains) + 0.6 * span]);
    grid(ax2, 'on');
    title(ax2, 'Gain and radiation efficiency at the design frequency', ...
        'Interpreter', 'none', 'Color', 'k');

    if nargin >= 2 && ~isempty(basePath)
        save_figure(fig, basePath, cfg);
    end
end
