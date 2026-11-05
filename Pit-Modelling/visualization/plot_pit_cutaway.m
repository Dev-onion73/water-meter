% plot_pit_cutaway.m
% Section through the pit at mid-width.
%
% Every component is an axis-aligned box, so the section is exact: each box that
% crosses the cutting plane is truncated to it and re-meshed, giving a flat cut
% face instead of ragged clipped triangles.

function fig = plot_pit_cutaway(scene, opts)

    if nargin < 2
        opts = struct();
    end

    ycut = scene.config.cavity.internal(2) / 2;

    fig = figure('Name', sprintf('%s %s cutaway', scene.pit_id, scene.soil_id), ...
        'Position', [100 100 1050 800], 'Color', 'w', 'Visible', 'off');
    ax = axes(fig);
    hold(ax, 'on');

    for k = 1:numel(scene.components)
        c = scene.components(k);
        if strcmp(c.group, 'soil')
            draw_section(c, ycut, 0.12, 'none');
        end
    end

    for k = 1:numel(scene.components)
        c = scene.components(k);

        if strcmp(c.role, 'void') || strcmp(c.group, 'soil')
            continue;
        end

        draw_section(c, ycut, 1.0, [0.25 0.25 0.25]);
    end

    finish_axes(ax, scene, sprintf('%s - section at y = %.0f mm', ...
        scene.pit_id, ycut * 1e3));

    if isfield(opts, 'save') && ~isempty(opts.save)
        save_figure(fig, opts.save);
    end
end

function draw_section(comp, ycut, alpha, edgeColor)

    o = comp.origin;
    s = comp.size;

    if (o(2) + s(2)) <= ycut + 1e-12
        return;
    end

    newY = max(o(2), ycut);
    s(2) = (o(2) + s(2)) - newY;
    o(2) = newY;

    if s(2) <= 1e-9
        return;
    end

    c = box_component(comp.id, comp.name, comp.group, comp.material, ...
        o, s, comp.role, comp.provenance);

    patch('Faces', c.faces, 'Vertices', c.vertices, ...
        'FaceColor', material_color(c.material), ...
        'FaceAlpha', alpha, ...
        'EdgeColor', edgeColor, ...
        'LineWidth', 0.1);
end
