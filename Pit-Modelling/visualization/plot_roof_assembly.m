% plot_roof_assembly.m
% Exploded view of the roof layers, which is where the penetration-relevant
% interfaces live. Components are separated upward and labelled.

function fig = plot_roof_assembly(scene, opts)

    if nargin < 2
        opts = struct();
    end

    groups = {'roof', 'strip', 'plate', 'paver', 'cover'};
    sel = ismember({scene.components.group}, groups);

    if ~any(sel)
        fig = [];
        return;
    end

    roofComps = scene.components(sel);

    height = scene.bounds.structure.size(3);
    step = 0.18 * max(height, 0.5);

    fig = figure('Name', sprintf('%s roof assembly', scene.pit_id), ...
        'Position', [100 100 1050 800], 'Color', 'w', 'Visible', 'off');
    ax = axes(fig);
    hold(ax, 'on');

    labelled = {};
    handles = [];
    labels = {};

    paverFullCover = sum(strcmp({roofComps.group}, 'paver')) == 1;

    for k = 1:numel(roofComps)
        c = roofComps(k);
        c.vertices = c.vertices + [0 0 step * layer_level(c.group)];

        h = draw_component(c, 0.95, [0.15 0.15 0.15]);

        if ~any(strcmp(labelled, c.group))
            labelled{end+1} = c.group; %#ok<AGROW>
            handles(end+1) = h; %#ok<AGROW>
            labels{end+1} = layer_label(c.group, paverFullCover); %#ok<AGROW>
        end
    end

    view(3);
    axis equal;
    grid on;
    box on;
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k', 'ZColor', 'k');
    xlabel('x (m)');
    ylabel('y (m)');
    zlabel('z (m)');

    if strcmp(scene.config.roof.type, 'assembly')
        roofText = sprintf('roof assembly, variant %s', ...
            upper(scene.config.roof.variant));
    else
        roofText = 'RCC roof with access opening';
    end

    title(sprintf('%s (%s) - %s', scene.pit_id, scene.label, roofText), ...
        'Interpreter', 'none', 'Color', 'k');

    lg = legend(ax, handles, labels, 'Location', 'northoutside', ...
        'Orientation', 'horizontal', 'Interpreter', 'none');
    set(lg, 'Color', 'w', 'TextColor', 'k', 'EdgeColor', [0.3 0.3 0.3]);

    if isfield(opts, 'save') && ~isempty(opts.save)
        save_figure(fig, opts.save);
    end
end

function label = layer_label(group, paverFullCover)

    switch group
        case 'roof'
            label = 'RCC roof slab';
        case 'strip'
            label = 'Concrete strip';
        case 'plate'
            label = 'Metal access lid';
        case 'paver'
            if paverFullCover
                label = 'Paver layer (full cover)';
            else
                label = 'Paver ring (cut out at lid)';
            end
        case 'cover'
            label = 'Access cover';
        otherwise
            label = group;
    end
end

function level = layer_level(group)

    % Components belonging to one construction layer move together, so a ring
    % made of several strips stays intact in the exploded view.

    switch group
        case {'roof', 'strip'}
            level = 0;
        case {'cover', 'plate'}
            level = 1;
        case 'paver'
            level = 2;
        otherwise
            level = 0;
    end
end
