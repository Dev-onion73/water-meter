% draw_component.m
% Adds one component as an unlit patch. Shared by every plotting function.
%
% These are geometry-inspection figures, not renderings: flat material colour
% plus a thin outline keeps every face readable regardless of orientation.

function h = draw_component(comp, faceAlpha, edgeColor)

    if nargin < 2
        faceAlpha = 1;
    end
    if nargin < 3
        edgeColor = [0.25 0.25 0.25];
    end

    h = patch('Faces', comp.faces, 'Vertices', comp.vertices, ...
        'FaceColor', material_color(comp.material), ...
        'FaceAlpha', faceAlpha, ...
        'EdgeColor', edgeColor, ...
        'LineWidth', 0.1);
end
