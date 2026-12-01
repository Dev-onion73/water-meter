% probe_spec.m
% Bare-wire probe feed geometry for the A1-diy antenna.
%
% The physical feed is a PEC pin from the ground plane through the 10 mm foam
% to the patch. The ground plane has a clearance hole; the annulus between the
% pin and the hole is air and is the LumpedPort surface.
%
% All dimensions in metres. The square pin/hole are the rectilinear-mesh
% approximation of the round wire/clearance hole.

function p = probe_spec(spec, opts)

    if nargin < 2 || isempty(opts), opts = struct(); end

    p.feed_x = spec.drive_x;
    p.feed_y = spec.drive_y;

    p.pin  = 0.0006;   % 0.6 mm square pin
    p.hole = 0.0020;   % 2.0 mm square clearance hole
    if isfield(opts, 'pin')  && ~isempty(opts.pin),  p.pin  = opts.pin;  end
    if isfield(opts, 'hole') && ~isempty(opts.hole), p.hole = opts.hole; end

    p.z0 = spec.ground_z;
    p.z1 = spec.patch_z;
    p.R  = 50.0;
    p.gap = 0.0001;
    if isfield(opts, 'gap') && ~isempty(opts.gap), p.gap = opts.gap; end
    p.z_gap = p.z0 + p.gap;

    p.pin_x0  = p.feed_x - p.pin/2;
    p.pin_x1  = p.feed_x + p.pin/2;
    p.pin_y0  = p.feed_y - p.pin/2;
    p.pin_y1  = p.feed_y + p.pin/2;

    p.hole_x0 = p.feed_x - p.hole/2;
    p.hole_x1 = p.feed_x + p.hole/2;
    p.hole_y0 = p.feed_y - p.hole/2;
    p.hole_y1 = p.feed_y + p.hole/2;

    p.port_area       = p.hole^2 - p.pin^2;
    p.pin_bottom_area = p.pin^2;
end
