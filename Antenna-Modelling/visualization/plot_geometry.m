% plot_geometry.m
% Dimensioned schematic of the antenna: plan view and side view, in millimetres.
%
% show() gives a rendered structure; this gives the engineering drawing with the
% numbers that define the design, which is what the report needs.

function fig = plot_geometry(ant, info, id, basePath, cfg)

    if nargin < 5
        cfg = project_config();
    end

    kind = class(ant);

    fig = figure('Name', sprintf('%s geometry', id), 'Color', 'w', ...
        'Visible', 'off', 'Position', [100 100 1050 520]);
    tl = tiledlayout(fig, 1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

    ax1 = nexttile(tl);
    hold(ax1, 'on');

    if strcmpi(kind, 'patchMicrostrip')
        draw_patch_plan(ax1, ant);
    else
        draw_monopole_plan(ax1, ant);
    end

    ax2 = nexttile(tl);
    hold(ax2, 'on');

    if strcmpi(kind, 'patchMicrostrip')
        draw_patch_side(ax2, ant);
    else
        draw_monopole_side(ax2, ant);
    end

    title(tl, sprintf('%s - geometry (%s)', id, info.label), ...
        'Interpreter', 'none', 'Color', 'k');

    if nargin >= 4 && ~isempty(basePath)
        save_figure(fig, basePath, cfg);
    end
end

% ------------------------------------------------------------------- patch

function draw_patch_plan(ax, ant)

    L = ant.Length * 1e3;
    W = ant.Width * 1e3;
    GL = ant.GroundPlaneLength * 1e3;
    GW = ant.GroundPlaneWidth * 1e3;
    fx = ant.FeedOffset(1) * 1e3;

    rectangle(ax, 'Position', [-GL/2, -GW/2, GL, GW], ...
        'EdgeColor', [0.45 0.45 0.45], 'LineStyle', '--', 'LineWidth', 1.2);
    rectangle(ax, 'Position', [-L/2, -W/2, L, W], ...
        'FaceColor', [0.75 0.80 0.90], 'EdgeColor', [0.15 0.25 0.55], ...
        'LineWidth', 1.4);
    plot(ax, fx, 0, 'o', 'MarkerSize', 7, 'MarkerFaceColor', [0.85 0.20 0.15], ...
        'MarkerEdgeColor', 'k');

    text(ax, 0, W/2 + 0.06 * GW, sprintf('L = %.1f mm', L), ...
        'HorizontalAlignment', 'center', 'Color', 'k');
    text(ax, L/2 + 0.04 * GL, 0, sprintf('W = %.1f mm', W), ...
        'HorizontalAlignment', 'left', 'Color', 'k');
    text(ax, fx, -0.09 * GW, sprintf('feed %.1f mm', fx), ...
        'HorizontalAlignment', 'center', 'Color', [0.6 0.1 0.1], 'FontSize', 8);

    axis(ax, 'equal');
    axis(ax, [-GL/2 - 0.12*GL, GL/2 + 0.12*GL, -GW/2 - 0.15*GW, GW/2 + 0.15*GW]);
    grid(ax, 'on');
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    xlabel(ax, 'x (mm)');
    ylabel(ax, 'y (mm)');
    title(ax, sprintf('Plan view, ground %.0f x %.0f mm', GL, GW), ...
        'Interpreter', 'none', 'Color', 'k');
end

function draw_patch_side(ax, ant)

    L = ant.Length * 1e3;
    GL = ant.GroundPlaneLength * 1e3;
    h = ant.Height * 1e3;
    fx = ant.FeedOffset(1) * 1e3;

    % ground plane
    plot(ax, [-GL/2, GL/2], [0 0], 'k-', 'LineWidth', 2.0);
    % substrate
    rectangle(ax, 'Position', [-GL/2, 0, GL, h], ...
        'FaceColor', [0.86 0.86 0.82], 'EdgeColor', [0.4 0.4 0.4]);
    % patch
    plot(ax, [-L/2, L/2], [h h], '-', 'LineWidth', 3.0, ...
        'Color', [0.15 0.25 0.55]);
    % feed probe
    plot(ax, [fx fx], [0 h], '-', 'LineWidth', 1.6, 'Color', [0.85 0.20 0.15]);

    text(ax, 0, h + 0.35 * max(h, 1), sprintf('patch, h = %.2f mm', h), ...
        'HorizontalAlignment', 'center', 'Color', 'k');
    text(ax, -GL/2, 3.1 * h, 'vertical scale exaggerated', ...
        'HorizontalAlignment', 'left', 'Color', [0.4 0.4 0.4], 'FontSize', 8);

    % Equal aspect would flatten a 1.6 mm substrate against a 220 mm ground,
    % so the side view is deliberately stretched vertically.
    xlim(ax, [-GL/2 - 0.1*GL, GL/2 + 0.1*GL]);
    ylim(ax, [-1.0, 3.4 * h]);
    grid(ax, 'on');
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    xlabel(ax, 'x (mm)');
    ylabel(ax, 'z (mm)');
    title(ax, 'Side view (substrate and probe feed)', ...
        'Interpreter', 'none', 'Color', 'k');
end

% ---------------------------------------------------------------- monopole

function draw_monopole_plan(ax, ant)

    GL = ant.GroundPlaneLength * 1e3;
    GW = ant.GroundPlaneWidth * 1e3;

    rectangle(ax, 'Position', [-GL/2, -GW/2, GL, GW], ...
        'FaceColor', [0.80 0.82 0.86], 'EdgeColor', [0.4 0.4 0.4]);
    plot(ax, 0, 0, 'o', 'MarkerSize', 8, 'MarkerFaceColor', [0.85 0.20 0.15], ...
        'MarkerEdgeColor', 'k');

    axis(ax, 'equal');
    axis(ax, [-GL/2 - 0.1*GL, GL/2 + 0.1*GL, -GW/2 - 0.1*GW, GW/2 + 0.1*GW]);
    grid(ax, 'on');
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    xlabel(ax, 'x (mm)');
    ylabel(ax, 'y (mm)');
    title(ax, sprintf('Plan view, ground %.0f x %.0f mm', GL, GW), ...
        'Interpreter', 'none', 'Color', 'k');
end

function draw_monopole_side(ax, ant)

    H = ant.Height * 1e3;
    W = ant.Width * 1e3;
    GL = ant.GroundPlaneLength * 1e3;

    plot(ax, [-GL/2, GL/2], [0 0], 'k-', 'LineWidth', 2.0);
    plot(ax, [0 0], [0 H], '-', 'LineWidth', max(W, 1.5), ...
        'Color', [0.15 0.25 0.55]);

    text(ax, 0.04 * GL, H/2, sprintf('radiator %.1f mm', H), ...
        'HorizontalAlignment', 'left', 'Color', 'k');

    axis(ax, 'equal');
    axis(ax, [-GL/2 - 0.1*GL, GL/2 + 0.1*GL, -0.15*H, 1.2*H]);
    grid(ax, 'on');
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k');
    xlabel(ax, 'x (mm)');
    ylabel(ax, 'z (mm)');
    title(ax, 'Side view (monopole over ground)', ...
        'Interpreter', 'none', 'Color', 'k');
end
