% plot_material_regions.m
% Regions coloured by electromagnetic material assignment, with provenance of
% each assignment available in the report.

function fig = plot_material_regions(scene, opts)

    if nargin < 2
        opts = struct();
    end

    fig = figure('Name', sprintf('%s %s material regions', ...
        scene.pit_id, scene.soil_id), 'Position', [100 100 1050 800], ...
        'Color', 'w', 'Visible', 'off');
    ax = axes(fig);
    hold(ax, 'on');

    keys = {};
    handles = [];

    for k = 1:numel(scene.components)
        c = scene.components(k);

        if strcmp(c.role, 'void')
            h = patch('Faces', c.faces, 'Vertices', c.vertices, ...
                'FaceColor', 'none', 'EdgeColor', [0.2 0.5 0.9], ...
                'LineStyle', '--', 'LineWidth', 0.8);
        else
            alpha = 1.0;
            if strcmp(c.group, 'soil')
                h = draw_component(c, 0.18, 'none');
            else
                h = draw_component(c, alpha);
            end
        end

        if ~any(strcmp(keys, c.material))
            keys{end+1} = c.material; %#ok<AGROW>
            handles(end+1) = h; %#ok<AGROW>
        end
    end

    labels = keys;
    for k = 1:numel(keys)
        idx = find(strcmp({scene.materials.key}, keys{k}), 1);
        if ~isempty(idx)
            labels{k} = scene.materials(idx).name;
        end
    end

    lg = legend(ax, handles, labels, 'Location', 'eastoutside', 'Interpreter', 'none');
    set(lg, 'Color', 'w', 'TextColor', 'k', 'EdgeColor', [0.3 0.3 0.3]);

    finish_axes(ax, scene, sprintf('%s (%s) - EM material regions, %s', ...
        scene.pit_id, scene.label, lower(scene.config.soil.name)));

    if isfield(opts, 'save') && ~isempty(opts.save)
        save_figure(fig, opts.save);
    end
end
