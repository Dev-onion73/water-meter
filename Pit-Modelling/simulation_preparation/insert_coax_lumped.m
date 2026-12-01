% insert_coax_lumped.m
% Add a coax-cable feed with an internal coaxial LumpedPort to the A1-diy.
%
%   [scene, surfs, extra, p] = insert_coax_lumped(scene, spec, opts)
%
% The coax runs from a port plane below the ground up to the ground plane:
%   PTFE dielectric   2.0 x 2.0 mm
%   inner pin         0.6 x 0.6 mm
%   outer conductor   PEC walls on the PTFE box
%   port              air/PTFE annulus at z_port, LumpedPort R=50, +R
%
% The pin continues through the 10 mm foam to the patch. The ground plane has
% a 2.0 mm clearance hole; the coax outer conductor connects to the ground.
%
% This is the G2 alternate-port model: a coax cable instead of the bare-wire
% air annulus at the ground plane.

function [scene, surfs, extra, p] = insert_coax_lumped(scene, spec, opts)

    if nargin < 3 || isempty(opts), opts = struct(); end

    [scene, surfs, extra] = insert_a1diy(scene, spec, opts);

    keep = true(1, numel(surfs));
    for k = 1:numel(surfs)
        if any(surfs(k).tag == [101 103])
            keep(k) = false;
        end
    end
    surfs = surfs(keep);

    p = probe_spec(spec, opts);
    p.coax = 0.0020;
    p.z_port = -0.3400;
    if isfield(opts, 'coax') && ~isempty(opts.coax), p.coax = opts.coax; end
    if isfield(opts, 'z_port') && ~isempty(opts.z_port), p.z_port = opts.z_port; end

    cx = spec.centre(1);  cy = spec.centre(2);
    gx0 = cx - spec.ground(1)/2;  gx1 = cx + spec.ground(1)/2;
    gy0 = cy - spec.ground(2)/2;  gy1 = cy + spec.ground(2)/2;

    hx0 = p.feed_x - p.coax/2;  hx1 = p.feed_x + p.coax/2;
    hy0 = p.feed_y - p.coax/2;  hy1 = p.feed_y + p.coax/2;

    % ---------------- PTFE dielectric volume ----------------
    if ~any(strcmp({scene.materials.key}, 'ptfe'))
        m.key = 'ptfe';
        m.name = 'PTFE coax dielectric';
        m.construction.spec = 'PTFE coax dielectric, assumed';
        m.em.epsilon_r = 2.1;
        m.em.conductivity = 2.0e-5;
        m.em.relative_mu = 1.0;
        m.em.frequency = 865e6;
        m.provenance.source = 'assumption';
        m.provenance.confidence = 'medium';
        m.provenance.notes = ['PTFE eps_r 2.1, tan_delta 2e-4 at 865 MHz; ' ...
            'coax dielectric for the G2 alternate-port model.'];
        scene.materials(end+1) = m;
    end

    prov = make_provenance('assumption', 'medium', 'provisional', ...
        'G2 coax cable: 2 mm PTFE, 0.6 mm pin, PEC outer conductor.');
    ptfe = box_component('COAX.PTFE', 'Coax PTFE dielectric', 'coax', 'ptfe', ...
        [hx0, hy0, p.z_port], [p.coax, p.coax, p.z0 - p.z_port], 'solid', prov);
    scene.components(end+1) = ptfe;
    scene.bounds = scene_bounds(scene.components);

    % ---------------- ground plane with 2 mm clearance hole ----------------
    surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
        [gx0, hx0], [gy0, gy1]);
    surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
        [hx1, gx1], [gy0, gy1]);
    surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
        [hx0, hx1], [gy0, hy0]);
    surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', p.z0, ...
        [hx0, hx1], [hy1, gy1]);

    % ---------------- coax outer conductor PEC walls ----------------
    surfs(end+1) = surf(106, 'coax_outer', 'pec', 'x', hx0, ...
        [hy0, hy1], [p.z_port, p.z0]);
    surfs(end+1) = surf(106, 'coax_outer', 'pec', 'x', hx1, ...
        [hy0, hy1], [p.z_port, p.z0]);
    surfs(end+1) = surf(106, 'coax_outer', 'pec', 'y', hy0, ...
        [hx0, hx1], [p.z_port, p.z0]);
    surfs(end+1) = surf(106, 'coax_outer', 'pec', 'y', hy1, ...
        [hx0, hx1], [p.z_port, p.z0]);

    % ---------------- port annulus at z_port ----------------
    surfs(end+1) = surf(105, 'coax_port', 'lumpedport', 'z', p.z_port, ...
        [hx0, p.pin_x0], [hy0, hy1]);
    surfs(end+1) = surf(105, 'coax_port', 'lumpedport', 'z', p.z_port, ...
        [p.pin_x1, hx1], [hy0, hy1]);
    surfs(end+1) = surf(105, 'coax_port', 'lumpedport', 'z', p.z_port, ...
        [p.pin_x0, p.pin_x1], [hy0, p.pin_y0]);
    surfs(end+1) = surf(105, 'coax_port', 'lumpedport', 'z', p.z_port, ...
        [p.pin_x0, p.pin_x1], [p.pin_y1, hy1]);

    % ---------------- pin PEC walls and bottom ----------------
    surfs(end+1) = surf(107, 'probe_pin', 'pec', 'x', p.pin_x0, ...
        [p.pin_y0, p.pin_y1], [p.z_port, p.z1]);
    surfs(end+1) = surf(107, 'probe_pin', 'pec', 'x', p.pin_x1, ...
        [p.pin_y0, p.pin_y1], [p.z_port, p.z1]);
    surfs(end+1) = surf(107, 'probe_pin', 'pec', 'y', p.pin_y0, ...
        [p.pin_x0, p.pin_x1], [p.z_port, p.z1]);
    surfs(end+1) = surf(107, 'probe_pin', 'pec', 'y', p.pin_y1, ...
        [p.pin_x0, p.pin_x1], [p.z_port, p.z1]);
    surfs(end+1) = surf(107, 'probe_pin_bottom', 'pec', 'z', p.z_port, ...
        [p.pin_x0, p.pin_x1], [p.pin_y0, p.pin_y1]);

    % ---------------- grid planes ----------------
    extra.x = [extra.x, p.pin_x0, p.pin_x1, hx0, hx1];
    extra.y = [extra.y, p.pin_y0, p.pin_y1, hy0, hy1];
    extra.z = [extra.z, p.z_port, p.z0, p.z1];

    extra.x = extra.x(abs(extra.x - spec.drive_x) > 1e-9);
    extra.y = extra.y(abs(extra.y - (cy - spec.drive_width/2)) > 1e-9);
    extra.y = extra.y(abs(extra.y - (cy + spec.drive_width/2)) > 1e-9);

    extra.x = unique(round(extra.x / 1e-9) * 1e-9);
    extra.y = unique(round(extra.y / 1e-9) * 1e-9);
    extra.z = unique(round(extra.z / 1e-9) * 1e-9);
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
