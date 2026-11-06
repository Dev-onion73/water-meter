% design_a0.m
% Reference whip modelled from its datasheet: Lambdoid LWC-868-RD-RA-SMA-PLUG-02.
%
% Datasheet values used here:
%   frequency 860-928 MHz, gain 2.2 dBi, VSWR < 1.5, vertical polarisation,
%   overall length 210 mm, diameter 10 mm (housing), HPBW H 360 / V 25 deg.
%
% A 210 mm radiator at 865 MHz is 0.606 lambda, i.e. a 5/8-wave whip, not a
% quarter-wave. Its input impedance is strongly capacitive (59.5 - j217 ohm), and
% a real rubber duck contains a base loading coil. That coil is modelled as a
% series inductance computed to cancel the reactance at the design frequency.
%
% Not from the datasheet: the ground plane size. A whip mounts on the radio, so
% 120 x 120 mm is used as a documented assumption.

function [ant, info] = design_a0(opts)

    if nargin < 1
        opts = struct();
    end

    cfg = project_config();
    f0 = cfg.f0;

    m = monopole;
    m.Height = 0.210;             % datasheet overall length
    m.Width = 2e-3;               % radiating element inside the 10 mm radome
    m.GroundPlaneLength = 0.12;   % assumption, see header
    m.GroundPlaneWidth = 0.12;

    z0 = impedance(m, f0);
    L = -imag(z0) / (2 * pi * f0);

    % The load must be defined at every frequency that will be analysed, so it
    % is given as an ideal inductor (Z = jwL) across the sweep plus the campaign
    % frequencies. A single-frequency load makes the S11 sweep fail.
    fLoad = unique([cfg.sweep(:); cfg.frequencies(:); f0]);
    Zload = 1i * 2 * pi * fLoad * L;

    ant = m;
    ant.Load = lumpedElement('Impedance', Zload, 'Frequency', fLoad);

    fprintf('  A0: 210 mm whip (%.3f lambda), series L = %.2f nH\n', ...
        0.210 / (299792458 / f0), L * 1e9);

    info.id = 'A0';
    info.label = 'Commercial whip, LWC-868-RD-RA-SMA-PLUG-02 (5/8-wave model)';
    info.substrate = 'air';
    info.height = ant.Height;
    info.width = ant.Width;
    info.series_L_nH = L * 1e9;
    info.ground = [ant.GroundPlaneLength, ant.GroundPlaneWidth];
    info.datasheet = struct( ...
        'gain_dbi', 2.2, ...
        'vswr_max', 1.5, ...
        'band_hz', [860e6 928e6], ...
        'length_mm', 210, ...
        'diameter_mm', 10, ...
        'polarisation', 'vertical', ...
        'hpbw_az_deg', 360, ...
        'hpbw_el_deg', 25);
    info.notes = ['Datasheet model: 5/8-wave monopole with a base loading coil. ' ...
        'Ground-plane size is an assumption. Housing and radome are not modelled.'];
end
