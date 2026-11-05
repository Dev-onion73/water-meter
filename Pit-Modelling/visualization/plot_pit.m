% plot_pit.m
% Full assembled environment: structure, reinforcement, air cavity and soil.
%
% Soil is drawn first and very faintly, otherwise its transparency tints every
% structural surface behind it.

function fig = plot_pit(scene, opts)

    if nargin < 2
        opts = struct();
    end

    fig = figure('Name', sprintf('%s %s assembly', scene.pit_id, scene.soil_id), ...
        'Position', [100 100 1050 800], 'Color', 'w', 'Visible', 'off');
    ax = axes(fig);
    hold(ax, 'on');

    for k = 1:numel(scene.components)
        c = scene.components(k);
        if strcmp(c.group, 'soil')
            draw_component(c, 0.07, 'none');
        end
    end

    for k = 1:numel(scene.components)
        c = scene.components(k);

        if strcmp(c.role, 'void') || strcmp(c.group, 'soil')
            continue;
        end

        draw_component(c, 1.0);
    end

    finish_axes(ax, scene, sprintf('%s (%s) - assembled environment, %s', ...
        scene.pit_id, scene.label, lower(scene.config.soil.name)));

    if isfield(opts, 'save') && ~isempty(opts.save)
        save_figure(fig, opts.save);
    end
end
