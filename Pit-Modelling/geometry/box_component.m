% box_component.m
% Axis-aligned cuboid primitive with outward-facing triangles.
%
% Vertices are ordered so that every triangle normal points away from the
% solid, which makes the signed-volume check in validate_volumes positive
% without a sign heuristic.

function c = box_component(id, name, group, material, origin, size, role, prov)

    if any(size <= 0)
        error('box_component:size', 'Component "%s" has non-positive size.', id);
    end

    x0 = origin(1);  y0 = origin(2);  z0 = origin(3);
    x1 = x0 + size(1);  y1 = y0 + size(2);  z1 = z0 + size(3);

    V = [ x0 y0 z0
          x1 y0 z0
          x1 y1 z0
          x0 y1 z0
          x0 y0 z1
          x1 y0 z1
          x1 y1 z1
          x0 y1 z1 ];

    F = [ 1 4 3;  1 3 2      % bottom  -z
          5 6 7;  5 7 8      % top     +z
          1 2 6;  1 6 5      % front   -y
          3 4 8;  3 8 7      % back    +y
          4 1 5;  4 5 8      % left    -x
          2 3 7;  2 7 6 ];   % right   +x

    c.id         = id;
    c.name       = name;
    c.group      = group;
    c.material   = material;
    c.role       = role;
    c.origin     = origin;
    c.size       = size;
    c.vertices   = V;
    c.faces      = F;
    c.volume_m3  = prod(size);
    c.provenance = prov;
end
