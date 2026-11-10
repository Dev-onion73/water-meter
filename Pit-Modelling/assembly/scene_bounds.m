% scene_bounds.m
% Bounding boxes for a component collection, whole and per class.
%
%   all        every component, including soil and the air cavity
%   structure  the pit itself: walls, floor, roof, cover, plate, paver, rebar
%   soil       soil domain, plus any 'environment' block (e.g. air above grade)
%   cavity     the internal air void
%
% Components in group 'environment' (the air block above grade) extend the
% domain but are deliberately NOT part of the structure, so the voxeliser keeps
% them on the coarse grid.

function b = scene_bounds(comps)

    b.all       = empty_bounds();
    b.structure = empty_bounds();
    b.soil      = empty_bounds();
    b.cavity    = empty_bounds();

    for k = 1:numel(comps)
        c = comps(k);
        b.all = grow(b.all, c.origin, c.size);

        if strcmp(c.group, 'soil') || strcmp(c.group, 'environment')
            b.soil = grow(b.soil, c.origin, c.size);
        elseif strcmp(c.role, 'void')
            b.cavity = grow(b.cavity, c.origin, c.size);
        else
            b.structure = grow(b.structure, c.origin, c.size);
        end
    end
end

function e = empty_bounds()
    e.min  = inf(1, 3);
    e.max  = -inf(1, 3);
    e.size = [0 0 0];
end

function e = grow(e, origin, size)

    e.min = min(e.min, origin);
    e.max = max(e.max, origin + size);
    e.size = e.max - e.min;
end
