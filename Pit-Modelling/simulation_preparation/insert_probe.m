% insert_probe.m
% Replace the Phase 1 SurfaceCurrent drive with the bare-wire probe feed.
%
%   [scene, surfs, extra] = insert_probe(scene, spec, opts)
%
% The antenna metal remains internal PEC sheets. The probe adds:
%   tag 101  ground plane, split into four rectangles around a clearance hole
%   tag 105  air annulus at the ground plane (LumpedPort surface)
%   tag 107  pin PEC walls and pin bottom face
%
% The ground plane is the outer conductor; the pin is the inner conductor; the
% annulus is air. No PTFE, no coax barrel, no SurfaceCurrent.

function [scene, surfs, extra] = insert_probe(scene, spec, opts)

    if nargin < 3 || isempty(opts), opts = struct(); end

    [scene, surfs, extra] = insert_a1diy(scene, spec, opts);

    % Drop the Phase 1 full ground sheet and the SurfaceCurrent drive sheet.
    keep = true(1, numel(surfs));
    for k = 1:numel(surfs)
        if any(surfs(k).tag == [101 103])
            keep(k) = false;
        end
    end
    surfs = surfs(keep);

    p = probe_spec(spec, opts);

    cx = spec.centre(1);  cy = spec.centre(2);
    gx0 = cx - spec.ground(1)/2;  gx1 = cx + spec.ground(1)/2;
    gy0 = cy - spec.ground(2)/2;  gy1 = cy + spec.ground(2)/2;

    % ---------------- ground plane and port ----------------
    if isfield(opts, 'delta') && opts.delta
        % True delta-gap: solid ground, small vertical gap, normal port disk
        % at the probe base. The probe starts at z_gap; the ground is solid.
        surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
            [gx0, gx1], [gy0, gy1]);

        % Port on the vertical pin sides in the 0.1 mm gap; the E field is +Z.
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'x', p.pin_x0, ...
            [p.pin_y0, p.pin_y1], [p.z0, p.z_gap]);
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'x', p.pin_x1, ...
            [p.pin_y0, p.pin_y1], [p.z0, p.z_gap]);
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'y', p.pin_y0, ...
            [p.pin_x0, p.pin_x1], [p.z0, p.z_gap]);
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'y', p.pin_y1, ...
            [p.pin_x0, p.pin_x1], [p.z0, p.z_gap]);

        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'x', p.pin_x0, ...
            [p.pin_y0, p.pin_y1], [p.z_gap, p.z1]);
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'x', p.pin_x1, ...
            [p.pin_y0, p.pin_y1], [p.z_gap, p.z1]);
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'y', p.pin_y0, ...
            [p.pin_x0, p.pin_x1], [p.z_gap, p.z1]);
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'y', p.pin_y1, ...
            [p.pin_x0, p.pin_x1], [p.z_gap, p.z1]);

        extra.z = [extra.z, p.z_gap];
    else
        % ---------------- ground plane with a clearance hole ----------------
        surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
            [gx0, p.hole_x0], [gy0, gy1]);
        surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
            [p.hole_x1, gx1], [gy0, gy1]);
        surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
            [p.hole_x0, p.hole_x1], [gy0, p.hole_y0]);
        surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
            [p.hole_x0, p.hole_x1], [p.hole_y1, gy1]);

        % ---------------- air annulus: LumpedPort surface ----------------
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'z', p.z0, ...
            [p.hole_x0, p.pin_x0], [p.hole_y0, p.hole_y1]);
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'z', p.z0, ...
            [p.pin_x1, p.hole_x1], [p.hole_y0, p.hole_y1]);
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'z', p.z0, ...
            [p.pin_x0, p.pin_x1], [p.hole_y0, p.pin_y0]);
        surfs(end+1) = surf(105, 'probe_port', 'lumpedport', 'z', p.z0, ...
            [p.pin_x0, p.pin_x1], [p.pin_y1, p.hole_y1]);

        % ---------------- pin PEC walls ----------------
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'x', p.pin_x0, ...
            [p.pin_y0, p.pin_y1], [p.z0, p.z1]);
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'x', p.pin_x1, ...
            [p.pin_y0, p.pin_y1], [p.z0, p.z1]);
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'y', p.pin_y0, ...
            [p.pin_x0, p.pin_x1], [p.z0, p.z1]);
        surfs(end+1) = surf(107, 'probe_pin', 'pec', 'y', p.pin_y1, ...
            [p.pin_x0, p.pin_x1], [p.z0, p.z1]);

        % ---------------- pin bottom face (inside the aperture) ----------------
        surfs(end+1) = surf(107, 'probe_pin_bottom', 'pec', 'z', p.z0, ...
            [p.pin_x0, p.pin_x1], [p.pin_y0, p.pin_y1]);
    end

    % ---------------- grid planes ----------------
    extra.x = [extra.x, p.pin_x0, p.pin_x1, p.hole_x0, p.hole_x1];
    extra.y = [extra.y, p.pin_y0, p.pin_y1, p.hole_y0, p.hole_y1];

    % Remove the old SurfaceCurrent-only planes (pin centre, drive width).
    extra.x = extra.x(abs(extra.x - spec.drive_x) > 1e-9);
    extra.y = extra.y(abs(extra.y - (cy - spec.drive_width/2)) > 1e-9);
    extra.y = extra.y(abs(extra.y - (cy + spec.drive_width/2)) > 1e-9);

    extra.x = unique(round(extra.x / 1e-9) * 1e-9);
    extra.y = unique(round(extra.y / 1e-9) * 1e-9);
end

function s = surf(tag, name, role, axis, coord, r1, r2)

    s.tag   = tag;
    s.name  = name;
    s.role  = role;
    s.axis  = axis;
    s.coord = coord;
    s.r1    = r1;
    s.r2    = r2;
end
