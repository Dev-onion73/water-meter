% plot_reinforcement.m
% Reinforcement layout with the concrete shown as edges only, so bar position
% and cover can be judged against the structural outline.

function fig = plot_reinforcement(scene, opts)

    if nargin < 2
        opts = struct();
    end

    fig = figure('Name', sprintf('%s reinforcement', scene.pit_id), ...
        'Position', [100 100 1050 800], 'Color', 'w', 'Visible', 'off');
    ax = axes(fig);
    hold(ax, 'on');

    for k = 1:numel(scene.components)
        c = scene.components(k);

        if strcmp(c.group, 'rebar')
            draw_component(c, 1.0);
        elseif any(strcmp(c.group, {'wall', 'floor', 'roof', 'strip', 'cover'}))
            patch('Faces', c.faces, 'Vertices', c.vertices, ...
                'FaceColor', 'none', 'EdgeColor', [0.55 0.55 0.55], ...
                'LineStyle', ':', 'LineWidth', 0.5);
        end
    end

    finish_axes(ax, scene, sprintf( ...
        '%s - provisional reinforcement (%g mm @ %g mm), not structurally checked', ...
        scene.pit_id, scene.config.reinforcement.wall.diameter * 1e3, ...
        scene.config.reinforcement.wall.spacing * 1e3));

    if isfield(opts, 'save') && ~isempty(opts.save)
        save_figure(fig, opts.save);
    end
end
