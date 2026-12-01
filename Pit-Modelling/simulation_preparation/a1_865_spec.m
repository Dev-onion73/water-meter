% a1_diy_spec.m
% Geometry and material constants for the A1-diy antenna used in S2.
%
% S1 closure: copper tape on a 10 mm XPS foam slab over a 300 x 250 mm metal
% ground plate, no PCB. The 3D model in
% Antenna-Modelling/results/antennas-3d.html gives the final dimensions:
%
%   patch      154.02 x 100.00 mm
%   ground     300.00 x 250.00 mm
%   foam       10.00 mm, eps_r 1.05, tan_delta 0.001 at 865 MHz
%   feed       27.72 mm from patch centre in +x
%
% All values returned in metres. The antenna stack is centred on the cavity
% centre by default: ground plane at z = 0.245 m, patch at z = 0.255 m for an
% R1 cavity whose internal height is 0.500 m.

function s = a1_865_spec(varargin)

    if nargin >= 1 && isstruct(varargin{1})
        opts = varargin{1};
    else
        opts = struct();
    end

    s.id = 'A1-865';
    s.label = 'Copper tape on 10 mm XPS foam, no PCB';

    s.patch   = [0.15402, 0.10000];   % x, y
    s.ground  = [0.30000, 0.25000];   % x, y
    s.foam_thickness = 0.010;
    s.foam_epsr      = 1.05;
    s.foam_sigma     = 5.05e-5;       % tan_delta 0.001 at 865 MHz
    s.loss_tangent   = 0.001;
    s.feed_offset    = 0.02772;       % from patch centre, +x
    if isfield(opts, 'feed_offset') && ~isempty(opts.feed_offset)
        s.feed_offset = opts.feed_offset;
    end
    s.drive_width    = 0.001;         % SurfaceCurrent sheet width
    s.conductor_t    = 0.00007;       % 70 um copper in the S1 model

    % Placement. Default is the absolute centre of the R1 cavity:
    % x = 0.300, y = 0.225, z = 0.250. The 10 mm stack is centred on z:
    % ground at 0.245, patch at 0.255.
    s.centre = [0.300, 0.225];
    s.stack_centre_z = 0.250;

    if isfield(opts, 'centre') && ~isempty(opts.centre)
        s.centre = opts.centre;
    end
    if isfield(opts, 'stack_centre_z') && ~isempty(opts.stack_centre_z)
        s.stack_centre_z = opts.stack_centre_z;
    end
    if isfield(opts, 'ground_z') && ~isempty(opts.ground_z)
        s.ground_z = opts.ground_z;
    else
        s.ground_z = s.stack_centre_z - s.foam_thickness / 2;
    end

    s.ground_centre = [s.centre, s.ground_z];
    s.patch_z       = s.ground_z + s.foam_thickness;
    s.patch_centre  = [s.centre, s.patch_z];
    s.drive_x       = s.centre(1) + s.feed_offset;
    s.drive_y       = s.centre(2);

    s.provenance.source     = 'S1 closure / antennas-3d.html';
    s.provenance.confidence = 'medium';
    s.provenance.notes      = ['Dimensions from the S1 buildable model. ' ...
        'The 10 mm foam is a book value (eps_r 1.05, tan_delta 0.001); ' ...
        'the copper is 70 um in the 3D model and is treated as a PEC sheet ' ...
        'here because 70 um is far above the 2.2 um skin depth at 865 MHz.'];
end
