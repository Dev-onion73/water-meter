% plot_geometry3d.m
% Three-dimensional view of the antenna design, built from its parameters.
%
% The toolbox render hides the ground plane under the substrate and carries no
% dimensions, so this builds the scene explicitly: ground, substrate, patch and
% feed, with the substrate translucent and the dimension set in the title.

function fig = plot_geometry3d(ant, info, id, basePath, cfg)

    if nargin < 5
        cfg = project_config();
    end

    kind = class(ant);

    fig = figure('Name', sprintf('%s 3D geometry', id), 'Color', 'w', ...
        'Visible', 'off', 'Position', [100 100 1000 780]);
    ax = axes(fig);
    hold(ax, 'on');

    if strcmpi(kind, 'patchMicrostrip')
        d = draw_patch3d(ax, ant);
        dims = sprintf('L %.1f x W %.1f mm, h %.2f mm, ground %.0f x %.0f mm', ...
            ant.Length * 1e3, ant.Width * 1e3, ant.Height * 1e3, ...
            ant.GroundPlaneLength * 1e3, ant.GroundPlaneWidth * 1e3);
    else
        d = draw_monopole3d(ax, ant);
        dims = sprintf('radiator %.1f mm, ground %.0f x %.0f mm', ...
            ant.Height * 1e3, ant.GroundPlaneLength * 1e3, ...
            ant.GroundPlaneWidth * 1e3);
    end

    view(ax, 35, 28);
    grid(ax, 'on');
    box(ax, 'on');

    % A 1.6 mm substrate against a 220 mm ground is invisible at true scale, so
    % the vertical axis is stretched and the factor is stated on the plot.
    if strcmpi(kind, 'patchMicrostrip')
        GL = ant.GroundPlaneLength * 1e3;
        GW = ant.GroundPlaneWidth * 1e3;
        h  = max(ant.Height * 1e3, 0.2);
        zscale = max(1, round(0.15 * GL / h));
        zlim(ax, [-0.6, 4.0 * h]);
        zticks(ax, [0, h]);
        zticklabels(ax, {'0', sprintf('%.1f', h)});
    else
        GL = ant.GroundPlaneLength * 1e3;
        GW = ant.GroundPlaneWidth * 1e3;
        h  = ant.Height * 1e3;
        zscale = 1;
        zlim(ax, [-0.05 * h, 1.1 * h]);
        zticks(ax, [0, h/2, h]);
        zticklabels(ax, {'0', sprintf('%.0f', h/2), sprintf('%.0f', h)});
    end

    daspect(ax, [1 1 zscale]);
    xlim(ax, [-0.62 * GL, 0.62 * GL]);
    ylim(ax, [-0.62 * GW, 0.62 * GW]);

    if zscale > 1
        text(ax, -0.55 * GL, 0.55 * GW, 3.0 * h, ...
            sprintf('vertical scale exaggerated x%d', zscale), ...
            'Color', [0.4 0.4 0.4], 'FontSize', 8);
    end

    xlabel(ax, 'x (mm)');
    ylabel(ax, 'y (mm)');
    zlabel(ax, 'z (mm)');
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k', 'ZColor', 'k', ...
        'GridColor', [0.75 0.75 0.75]);

    lg = legend(ax, d.handles, d.labels, 'Location', 'northeastoutside', ...
        'Interpreter', 'none');
    set(lg, 'Color', 'w', 'TextColor', 'k', 'EdgeColor', [0.3 0.3 0.3]);

    title(ax, sprintf('%s - 3D geometry  (%s)', id, dims), ...
        'Interpreter', 'none', 'Color', 'k');

    if nargin >= 4 && ~isempty(basePath)
        save_figure(fig, basePath, cfg);
    end
end

% ------------------------------------------------------------------- patch

function d = draw_patch3d(ax, ant)

    L  = ant.Length * 1e3;
    W  = ant.Width * 1e3;
    GL = ant.GroundPlaneLength * 1e3;
    GW = ant.GroundPlaneWidth * 1e3;
    h  = max(ant.Height * 1e3, 0.2);
    fx = ant.FeedOffset(1) * 1e3;

    % ground plane as a thin slab, so it is visible from below too
    draw_box(ax, [-GL/2, -GW/2, -0.5], [GL, GW, 0.5], ...
        [0.55 0.57 0.60], 1.0, [0.35 0.35 0.35]);

    % substrate, translucent so the ground and feed stay visible
    hs = draw_box(ax, [-GL/2, -GW/2, 0], [GL, GW, h], ...
        [0.30 0.65 0.55], 0.35, [0.25 0.45 0.40]);

    % patch as a thin copper slab at the substrate top
    hp = draw_box(ax, [-L/2, -W/2, h], [L, W, max(0.3, 0.02 * h)], ...
        [0.85 0.60 0.20], 1.0, [0.55 0.35 0.10]);

    % probe feed from ground to patch
    fw = max(0.8, 0.01 * L);
    hf = draw_box(ax, [fx - fw/2, -fw/2, 0], [fw, fw, h + 0.2], ...
        [0.80 0.20 0.15], 1.0, [0.5 0.1 0.05]);

    d.handles = [hs, hp, hf];
    d.labels = {'Substrate', 'Patch', 'Feed'};
end

% ---------------------------------------------------------------- monopole

function d = draw_monopole3d(ax, ant)

    H  = ant.Height * 1e3;
    w  = max(ant.Width * 1e3, 1.0);
    GL = ant.GroundPlaneLength * 1e3;
    GW = ant.GroundPlaneWidth * 1e3;

    hg = draw_box(ax, [-GL/2, -GW/2, -0.5], [GL, GW, 0.5], ...
        [0.55 0.57 0.60], 1.0, [0.35 0.35 0.35]);

    hw = draw_box(ax, [-w/2, -w/2, 0], [w, w, H], ...
        [0.85 0.60 0.20], 1.0, [0.55 0.35 0.10]);

    d.handles = [hg, hw];
    d.labels = {'Ground plane', 'Radiator'};
end

% ------------------------------------------------------------------ helper

function h = draw_box(ax, origin, size, faceColor, alpha, edgeColor)

    x0 = origin(1);  y0 = origin(2);  z0 = origin(3);
    x1 = x0 + size(1);  y1 = y0 + size(2);  z1 = z0 + size(3);

    V = [x0 y0 z0; x1 y0 z0; x1 y1 z0; x0 y1 z0; ...
         x0 y0 z1; x1 y0 z1; x1 y1 z1; x0 y1 z1];

    F = [1 4 3; 1 3 2; 5 6 7; 5 7 8; 1 2 6; 1 6 5; ...
         3 4 8; 3 8 7; 4 1 5; 4 5 8; 2 3 7; 2 7 6];

    h = patch(ax, 'Faces', F, 'Vertices', V, 'FaceColor', faceColor, ...
        'FaceAlpha', alpha, 'EdgeColor', edgeColor, 'LineWidth', 0.6);
end
