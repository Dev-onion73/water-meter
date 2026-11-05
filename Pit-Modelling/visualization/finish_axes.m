% finish_axes.m
% Common styling for 3D pit figures. Forces a light canvas so exported figures
% are readable regardless of the MATLAB theme in use.

function finish_axes(ax, scene, titleText)

    axes(ax);
    view(ax, 35, 25);
    axis(ax, 'equal');
    grid(ax, 'on');
    box(ax, 'on');

    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k', 'ZColor', 'k', ...
        'GridColor', [0.75 0.75 0.75], 'GridAlpha', 0.6);
    set(ax.Parent, 'Color', 'w');

    xlabel(ax, 'x (m)');
    ylabel(ax, 'y (m)');
    zlabel(ax, 'z (m)');

    b = scene.bounds.all;
    xlim(ax, [b.min(1) b.max(1)]);
    ylim(ax, [b.min(2) b.max(2)]);
    zlim(ax, [b.min(3) b.max(3)]);

    if nargin > 2
        title(ax, titleText, 'Interpreter', 'none', 'Color', 'k');
    end

    rotate3d(ax, 'on');
end
