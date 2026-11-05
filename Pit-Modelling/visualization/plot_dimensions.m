% plot_dimensions.m
% Structural outline with the three governing dimensions annotated. This is the
% figure used to confirm a model against the pit specification.

function fig = plot_dimensions(scene, opts)

    if nargin < 2
        opts = struct();
    end

    cfg = scene.config;
    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);
    D = cfg.cavity.internal(3);
    tw = cfg.wall.thickness;
    tf = cfg.floor.thickness;

    fig = figure('Name', sprintf('%s dimensions', scene.pit_id), ...
        'Position', [100 100 1050 800], 'Color', 'w', 'Visible', 'off');
    ax = axes(fig);
    hold(ax, 'on');

    for k = 1:numel(scene.components)
        c = scene.components(k);
        if any(strcmp(c.group, {'soil', 'rebar'})) || strcmp(c.role, 'void')
            continue;
        end
        patch('Faces', c.faces, 'Vertices', c.vertices, ...
            'FaceColor', material_color(c.material), ...
            'FaceAlpha', 0.35, 'EdgeColor', [0.25 0.25 0.25], ...
            'LineWidth', 0.4);
    end

    yo = -tw - 0.06;
    zo = -tf - 0.06;
    xo = -tw - 0.06;

    plot3(ax, [0 L], [yo yo], [zo zo], 'k-', 'LineWidth', 1.2);
    text(ax, L/2, yo, zo, sprintf(' L = %.0f mm', L * 1e3), ...
        'FontSize', 8, 'Interpreter', 'none');

    plot3(ax, [xo xo], [0 W], [zo zo], 'k-', 'LineWidth', 1.2);
    text(ax, xo, W/2, zo, sprintf(' W = %.0f mm', W * 1e3), ...
        'FontSize', 8, 'Interpreter', 'none');

    plot3(ax, [xo xo], [yo yo], [0 D], 'k-', 'LineWidth', 1.2);
    text(ax, xo, yo, D/2, sprintf(' D = %.0f mm', D * 1e3), ...
        'FontSize', 8, 'Interpreter', 'none');

    finish_axes(ax, scene, sprintf( ...
        '%s (%s) - internal %s mm, envelope %s mm', ...
        scene.pit_id, scene.label, ...
        mat2str(cfg.mm.cavity.internal_mm), ...
        mat2str(round(scene.bounds.structure.size * 1e3))));

    if isfield(opts, 'save') && ~isempty(opts.save)
        save_figure(fig, opts.save);
    end
end
