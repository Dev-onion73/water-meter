% insert_a1diy.m
% Insert the A1-diy antenna and the air-above-grade block into a pit scene.
%
%   [scene, surfs, extra] = insert_a1diy(scene, spec, opts)
%
% The antenna metal is NOT represented as volumes. The 70 um copper ground and
% patch are emitted as internal PEC sheets by export_palace_mesh, and the feed
% probe is a 1 x 10 mm SurfaceCurrent sheet. Only the 10 mm XPS foam is a volume.
%
% surfs fields:
%   tag, name, role ('pec'|'surfacecurrent'|'flux'), axis ('x'|'y'|'z'),
%   coord, r1, r2
% For axis 'z', r1 = x range and r2 = y range.
% For axis 'x', r1 = y range and r2 = z range.
% For axis 'y', r1 = x range and r2 = z range.
%
% extra fields x, y, z are additional grid planes that must exist in the
% voxeliser so every surface rectangle edge lands on a grid plane.

function [scene, surfs, extra] = insert_a1diy(scene, spec, opts)

    if nargin < 3 || isempty(opts)
        opts = struct();
    end
    if ~isfield(opts, 'air_above') || isempty(opts.air_above)
        opts.air_above = 0.300;
    end
    if ~isfield(opts, 'flux_z') || isempty(opts.flux_z)
        opts.flux_z = 0.750;
    end

    cx = spec.centre(1);
    cy = spec.centre(2);

    gx = spec.ground(1);   gy = spec.ground(2);
    px = spec.patch(1);    py = spec.patch(2);

    % ---------------- geometry: foam only ----------------
    foam_x0 = cx - px/2;
    foam_y0 = cy - py/2;
    foam_sx = px;
    foam_sy = py;
    if isfield(opts, 'foam_ground') && opts.foam_ground
        foam_x0 = cx - gx/2;
        foam_y0 = cy - gy/2;
        foam_sx = gx;
        foam_sy = gy;
    end

    prov = make_provenance('assumption', 'medium', 'provisional', ...
        'A1-diy 10 mm XPS foam spacer under the patch.');

    foam = box_component('A1-DIY.FOAM', 'A1-diy foam spacer', 'antenna', ...
        'foam_xps', ...
        [foam_x0, foam_y0, spec.ground_z], ...
        [foam_sx, foam_sy, spec.foam_thickness], 'solid', prov);

    % ---------------- domain: air above grade ----------------
    b0 = scene.bounds.all;

    scene.components(end+1) = foam;
    if opts.air_above > 0
        prov_air = make_provenance('assumption', 'low', 'provisional', ...
            ['Air block above grade for radiation. ' ...
             'Domain truncation must follow a convergence check.']);

        air_above = box_component('A1-DIY.AIR.ABOVE', 'Air above grade', ...
            'environment', 'air', ...
            [b0.min(1), b0.min(2), b0.max(3)], ...
            [b0.size(1), b0.size(2), opts.air_above], 'solid', prov_air);

        scene.components(end+1) = air_above;
    end
    scene.bounds = scene_bounds(scene.components);

    % ---------------- surface definitions ----------------
    surfs = struct('tag', {}, 'name', {}, 'role', {}, 'axis', {}, ...
                   'coord', {}, 'r1', {}, 'r2', {});

    surfs(end+1) = surf(101, 'antenna_ground', 'pec', 'z', spec.ground_z, ...
        [cx - gx/2, cx + gx/2], [cy - gy/2, cy + gy/2]);

    surfs(end+1) = surf(102, 'antenna_patch', 'pec', 'z', spec.patch_z, ...
        [cx - px/2, cx + px/2], [cy - py/2, cy + py/2]);

    surfs(end+1) = surf(103, 'antenna_drive', 'surfacecurrent', 'x', ...
        spec.drive_x, ...
        [cy - spec.drive_width/2, cy + spec.drive_width/2], ...
        [spec.ground_z, spec.patch_z]);

    b = scene.bounds.all;
    flux_z = opts.flux_z;
    if flux_z <= b0.max(3) || flux_z >= b.max(3)
        flux_z = 0.5 * (b0.max(3) + b.max(3));
    end
    surfs(end+1) = surf(104, 'upward_flux', 'flux', 'z', flux_z, ...
        [b.min(1), b.max(1)], [b.min(2), b.max(2)]);

    % ---------------- extra grid planes ----------------
    extra.x = [cx - gx/2, cx + gx/2, ...
               cx - px/2, cx + px/2, ...
               spec.drive_x];
    extra.y = [cy - gy/2, cy + gy/2, ...
               cy - py/2, cy + py/2, ...
               cy - spec.drive_width/2, cy + spec.drive_width/2];
    extra.z = [b0.max(3), flux_z, b.max(3)];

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
