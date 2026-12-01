function s = a1_433_spec(varargin)
% 433 MHz A1-Diy-style patch on 20 mm XPS foam.
%
% Electrical scaling from the 865 MHz A1-Diy (154.02 x 100 mm patch on
% 300 x 250 mm ground) by 865/433 = 1.9977. The ground is reduced to
% 500 x 350 mm so it fits inside the 600 x 450 mm R1 cavity.
%
% Feed offset is adjustable for 50 ohm matching.

    if nargin >= 1 && isstruct(varargin{1})
        opts = varargin{1};
    else
        opts = struct();
    end

    s.id = 'A1-433';
    s.label = '433 MHz scaled A1-Diy patch on 20 mm XPS foam';
    s.patch  = [0.30768, 0.19976];
    s.ground = [0.50000, 0.35000];
    s.foam_thickness = 0.020;
    s.foam_epsr = 1.05;
    s.foam_sigma = 5.05e-5;
    s.loss_tangent = 0.001;
    s.feed_offset = 0.07000;      % matched at 433 MHz (70 mm from centre)
    s.drive_width = 0.001;
    s.conductor_t = 0.00007;
    s.centre = [0.300, 0.225];
    s.stack_centre_z = 0.250;

    if isfield(opts, 'patch') && ~isempty(opts.patch), s.patch = opts.patch; end
    if isfield(opts, 'ground') && ~isempty(opts.ground), s.ground = opts.ground; end
    if isfield(opts, 'feed_offset') && ~isempty(opts.feed_offset)
        s.feed_offset = opts.feed_offset;
    end
    if isfield(opts, 'centre') && ~isempty(opts.centre), s.centre = opts.centre; end
    if isfield(opts, 'stack_centre_z') && ~isempty(opts.stack_centre_z)
        s.stack_centre_z = opts.stack_centre_z;
    end
    if isfield(opts, 'ground_z') && ~isempty(opts.ground_z)
        s.ground_z = opts.ground_z;
    else
        s.ground_z = s.stack_centre_z - s.foam_thickness / 2;
    end

    s.ground_centre = [s.centre, s.ground_z];
    s.patch_z = s.ground_z + s.foam_thickness;
    s.patch_centre = [s.centre, s.patch_z];
    s.drive_x = s.centre(1) + s.feed_offset;
    s.drive_y = s.centre(2);

    s.provenance.source = 'A1-Diy scaled 865/433';
    s.provenance.confidence = 'medium';
    s.provenance.notes = ['Patch and feed offset scaled from A1-Diy; ground ' ...
        'reduced to 500 x 350 mm to fit the 600 x 450 mm cavity.'];
end
