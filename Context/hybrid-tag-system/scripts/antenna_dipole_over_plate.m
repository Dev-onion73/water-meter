% antenna_dipole_over_plate.m
%
% Printed half-wave dipole at 865 MHz over a 316L tray floor, modelled to the
% KSP 600/600 spec. Reports what is needed to judge the design:
%
%   S11 / resonance   is it matched, and where does it actually resonate?
%   efficiency        how much of the accepted power is radiated?
%   far field         where does the pattern point, and how much gain?
%   range             free-space distance from the LoRa link budget
%
% Floor upwards (mm): the tray floor TOP face is z = 0, the antenna plane is
% z = H.
%
% THE GAP IS NOT AIR. In the real tag the 80 mm between the tray floor and the
% antenna is filled with tag body (PCB + potting) and bedding, eps_r ~3-6.
% A reflector's effect depends on ELECTRICAL height, so filling the gap with
% dielectric moves the antenna away from the plate in wavelength terms and can
% invert the reflector from a gain into a null. The gap is therefore a
% parameter, not an assumption:
%
%   gap_er = 1.0   air / foam void        (the original deck, h_elec = h)
%   gap_er = 3.0   solid tag body         (potting)
%   gap_er = 4.2   1.6 mm FR4 + tag body  (best single-value proxy)
%
% Cases:  free | plate300 | plate600
%
% Usage:
%   octave --no-gui --eval "antenna_dipole_over_plate('free', 80)"
%   octave --no-gui --eval "antenna_dipole_over_plate('free', 80, true)"  % quick
%   octave --no-gui --eval "antenna_dipole_over_plate('plate600', 80, true, 133, 1, 1, false, 3.0)"
%
% MESH NOTES (hard-won failures, do not regress):
%  * SmoothMeshLines(.., max_res, ..) subdivides the ENTIRE domain at max_res.
%    With a 260 mm domain and 1 mm max_res that is 130 M cells. The mesh here
%    is graded geometrically outward from the antenna instead.
%  * The arms are zero-thickness PEC sheets. A 35 um box would force a 35 um
%    cell and collapse the timestep.
%  * A lumped element must span at least one full cell, or openEMS logs
%    "Lumped Element snapping failed! Dimension is: 0", silently drops the
%    element, and every port sample reads zero. Hence a 4 mm gap with mesh
%    lines exactly at +-2 mm.

function antenna_dipole_over_plate(caseName, h_mm, quick, dipLenIn, domScale, dSeedIn, lossy, gapEr)

    addpath('/usr/share/CSXCAD/matlab');
    addpath('/usr/share/openEMS/matlab');

    % The packaged oct-files are built for another Octave version and the
    % install directory is root-owned, so they cannot be rebuilt in place.
    octDir = fullfile(getenv('HOME'), '.cache', 'openems-oct');
    if exist(octDir, 'dir'); addpath(octDir); end

    if nargin < 1 || isempty(caseName); caseName = 'free'; end
    if nargin < 2 || isempty(h_mm);     h_mm     = 80;     end
    if nargin < 3 || isempty(quick);    quick    = false;  end
    if nargin < 4 || isempty(dipLenIn); dipLenIn = 100;    end
    if nargin < 5 || isempty(domScale); domScale = 1.0;    end
    if nargin < 6 || isempty(dSeedIn);  dSeedIn  = 1.0;    end
    if nargin < 7 || isempty(lossy);    lossy    = false;  end
    if nargin < 8 || isempty(gapEr);    gapEr    = 1.0;    end

    %% ---------------- geometry
    c0   = 299792458;
    f0   = 865e6;
    lam0 = c0 / f0;                 % m
    unit = 1e-3;                    % mm

    dipLen = dipLenIn;              % tip-to-tip, mm
    dipWid = 12;                    % arm width, mm
    gap    = 4;                     % feed gap, mm -- needs >= 1 full cell
    armLen = dipLen / 2;
    pcbT   = 1.6;                   % FR4 thickness, mm

    plate = 0;
    if strcmp(caseName, 'plate300'); plate = 300; end
    if strcmp(caseName, 'plate600'); plate = 600; end
    steelT = 6;

    zPCB0 = h_mm;                   % PCB bottom face
    zArm  = h_mm + pcbT;            % arms, zero thickness

    lamMM  = lam0/unit;             % lambda in mm

    % The nf2ff surface must enclose every radiator AND every scatterer. A fixed
    % 0.58*lambda box is fine for a bare dipole but its surface passes straight
    % through a 600 mm reflector, discarding most of the reflected field.
    % Far-field surface must clear the radiator by >= lambda/2 (173 mm) and sit
    % outside the reflector. At 1.0 lambda the Dmax was still falling, so use
    % 1.5 lambda as the default and >= plate/2 + lambda/2 for the lid.
    % Matched-box study: the box must be IDENTICAL for free space and for the
    % plate, or the plate delta mixes two different truncation biases.
    % FIXB is set by env var so one script drives every case.
    FIXB = 1.5;
    if ~isempty(getenv('NFFF_LAMBDA')); FIXB = str2double(getenv('NFFF_LAMBDA')); end
    ffHalf = max(FIXB*lamMM, plate/2 + 0.5*lamMM);
    pmlPad = 0.35*lamMM;            % PML sits outside the far-field box

    % Domain must contain the structure, the far-field box, and the PML.
    domX = max(armLen, plate/2, ffHalf) + pmlPad;
    domY = max(dipWid/2, plate/2, ffHalf) + pmlPad;
    domZhi = zArm + ffHalf + pmlPad;   % ffHalf already >= lambda/2
    domZlo = min(zArm - ffHalf, -steelT) - pmlPad;

    if quick
        % Coarser air mesh only. The far-field box is NOT reduced: it must still
        % enclose the reflector or the pattern is wrong, not merely imprecise.
        domX = ffHalf + pmlPad;
        domY = ffHalf + pmlPad;
    end

    % Scale exactly once, here. Everything downstream (mesh grading and the
    % nf2ff box) is derived from these values and must not scale them again.
    domX   = domX   * domScale;
    domY   = domY   * domScale;
    domZhi = domZhi * domScale;
    domZlo = domZlo * domScale;

    fprintf('\n=== %s : dipole %d mm, gap %d mm, clearance h = %d mm ===\n', ...
            caseName, dipLen, gap, h_mm);
    fprintf('  lambda = %.1f mm, h/lambda = %.3f\n', lam0/unit, h_mm/(lam0/unit));

    %% ---------------- CSX
    CSX = InitCSX();

    CSX = AddMaterial(CSX, 'substrate');
    if lossy
        % FR4: tan_delta 0.02 at 865 MHz -> effective conductivity
        kapS = 2*pi*f0*8.854e-12*4.3*0.02;
        CSX = SetMaterialProperty(CSX, 'substrate', 'Epsilon', 4.3, 'Mue', 1, ...
                                  'Kappa', kapS);
        % 35 um copper at 5.8e7 S/m. A PEC sheet would hide the conductor loss
        % entirely, and that loss is the one number we are trying to measure.
        CSX = AddConductingSheet(CSX, 'copper', 5.8e7, 35e-6);
        fprintf('  lossy: copper 5.8e7 S/m x 35 um, FR4 tan_d 0.02\n');
    else
        CSX = SetMaterialProperty(CSX, 'substrate', 'Epsilon', 4.3, 'Mue', 1, ...
                                  'Kappa', 0);
        CSX = AddMetal(CSX, 'copper');
    end
    if plate > 0
        CSX = AddMetal(CSX, 'steel');    % an unused material aborts the solve
    end

    % ---- gap dielectric
    % The reflector's effect is set by ELECTRICAL height, so the fill between
    % the tray floor and the antenna is part of the electromagnetics, not a
    % detail. gapEr = 1 is the original air-filled deck.
    if gapEr > 1.0
        CSX = AddMaterial(CSX, 'gapfill');
        CSX = SetMaterialProperty(CSX, 'gapfill', 'Epsilon', gapEr, 'Mue', 1, ...
                                  'Kappa', 0);
        CSX = AddBox(CSX, 'gapfill', 12, [-plate/2, -plate/2, 0], ...
                     [ plate/2,  plate/2, zPCB0]);
    end

    % substrate: 12 mm wide strip under the arms, exactly the arm footprint
    CSX = AddBox(CSX, 'substrate', 10, [-armLen, -dipWid/2, zPCB0], ...
                 [armLen, dipWid/2, zArm]);

    % Arms. A PEC arm is a zero-thickness sheet, which openEMS accepts. A
    % conducting sheet needs a 2D primitive with the thickness carried by the
    % material, so both cases use a degenerate box in z.
    CSX = AddBox(CSX, 'copper', 20, [ gap/2, -dipWid/2, zArm], ...
                 [ armLen, dipWid/2, zArm]);
    CSX = AddBox(CSX, 'copper', 20, [-armLen, -dipWid/2, zArm], ...
                 [-gap/2, dipWid/2, zArm]);

    if plate > 0
        CSX = AddBox(CSX, 'steel', 15, [-plate/2, -plate/2, -steelT], ...
                     [ plate/2,  plate/2, 0]);
    end

    % Feed port across the gap, along x.
    [CSX, port] = AddLumpedPort(CSX, 5, 1, 50, ...
        [-gap/2, 0, zArm], [gap/2, 0, zArm], [1 0 0], true);

    %% ---------------- mesh
    dSeed = dSeedIn;                % mm at the feed
    dMax  = 12.0;                   % ~lambda/29 in air
    ratio = 1.4;
    if quick; dMax = 30.0; end

    % Dielectric fill shortens the wavelength by sqrt(eps_r), so the same 30 mm
    % cell is only ~lambda/5 in the gap instead of lambda/29. Grade to keep the
    % resolution in the fill comparable to air.
    if gapEr > 1.0
        dMax = min(dMax, dMax / sqrt(gapEr));
    end

    xNear = unique([-armLen:-4:-10, -6, -gap/2, 0, gap/2, 6, 10:4:armLen]);
    yNear = [-dipWid, -dipWid/2, 0, dipWid/2, dipWid];

    % The height must be a mesh line at every density, or the PCB/arm planes
    % snap to different cells and the results are not comparable between runs.
    % The conducting sheet thickness enters through the material property, but
    % the CELL it occupies must still be small compared with the geometry, or the
    % loss is smeared over millimetres of air. Anchor the arm plane tightly.
    zThin = min(dSeed, 0.2);
    zNear = unique([zPCB0, zArm - zThin, zArm, zArm + zThin]);

    if plate > 0
        zNear = unique([zNear, -steelT, 0]);
        xNear = unique([xNear, -plate/2, plate/2]);
        yNear = unique([yNear, -plate/2, plate/2]);
    end

    % The dielectric fill spans 0..h, so the grid must resolve it vertically.
    % Without these planes the fill is one 30 mm cell thick and the effective
    % permittivity seen by the antenna is a staircase, not the specified er.
    if gapEr > 1.0 && h_mm > 0
        nGap = max(4, ceil(h_mm / (dMax / sqrt(gapEr))));
        zNear = unique([zNear, linspace(0, h_mm, nGap + 1)]);
    end

    mesh.x = grade_out(xNear, domX, dSeed, ratio, dMax);
    mesh.y = grade_out(yNear, domY, dSeed*2, ratio, dMax);
    mesh.z = grade_out(zNear, domZhi, dSeed, ratio, dMax);
    mesh.z = unique([domZlo, mesh.z]);
    mesh   = AddPML(mesh, [8 8 8 8 8 8]);

    CSX = DefineRectGrid(CSX, unit, mesh);

    nx = numel(mesh.x)-1; ny = numel(mesh.y)-1; nz = numel(mesh.z)-1;
    fprintf('  mesh: %d x %d x %d = %.2f M cells\n', nx, ny, nz, nx*ny*nz/1e6);
    if ~quick && nx*ny*nz > 40e6
        error('mesh too large (%.0f M cells) -- loosen dMax', nx*ny*nz/1e6);
    end

    %% ---------------- FDTD
    FDTD = InitFDTD('NrTS', 300000, 'EndCriteria', 1e-4);
    FDTD = SetGaussExcite(FDTD, f0, f0*0.35);
    FDTD = SetBoundaryCond(FDTD, ...
        {'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8'});

    % nf2ff box: centred on the antenna, >= lambda/2 clear of it on every side
    % so the power integral sees radiation rather than stored reactive energy,
    % and strictly inside the PML so nothing is absorbed before it is recorded.
    % Centre the box vertically on the radiator. zArm + h_mm is the midpoint
    % between the antenna and its mirror image in the reflector.
    zMid  = max(zArm*0.5, zArm - ffHalf*0.5);
    [CSX, nf2ff] = CreateNF2FFBox(CSX, 'nf2ff', ...
        [-ffHalf, -ffHalf, zMid - ffHalf], ...
        [ ffHalf,  ffHalf, zMid + ffHalf]);
    fprintf('  nf2ff box: +/-%.0f mm horizontal (plate half-width %.0f mm)\n', ...
            ffHalf, plate/2);

    simPath = fullfile(tempdir(), ['ant_' caseName '_h' num2str(h_mm) ...
                                   '_er' num2str(gapEr)]);
    if exist(simPath, 'dir'); rmdir(simPath, 's'); end
    mkdir(simPath);
    WriteOpenEMS(fullfile(simPath, 'model.xml'), FDTD, CSX);

    % Never pass --disable-dumps: the port and nf2ff dumps ARE the data read
    % back below.
    fprintf('  solving...\n');
    t0 = tic;
    RunOpenEMS(simPath, 'model.xml', ...
               '--engine=multithreaded --numThreads=8', struct('Silent', 1));
    fprintf('  solved in %.1f s\n', toc(t0));

    %% ---------------- post-processing
    freq = linspace(0.75e9, 1.00e9, 51);

    % dumps have no extension; the loader needs one
    for nm = {port.U_filename, port.I_filename}
        src = fullfile(simPath, nm{1});
        if exist(src, 'file')
            copyfile(src, fullfile(simPath, [nm{1} '.txt']));
        end
    end
    port.U_filename = [port.U_filename '.txt'];
    port.I_filename = [port.I_filename '.txt'];

    port = calcLumpedPort(port, simPath, freq, 'RefImpedance', 50);

    s11 = port.uf.ref ./ port.uf.inc;
    S11_all = 20*log10(max(abs(s11), 1e-12));

    [S11_best, iBest] = min(S11_all);
    fRes = freq(iBest);

    [~, i0] = min(abs(freq - f0));
    S11_dB = S11_all(i0);

    Zin = port.uf.tot(i0) ./ port.if.tot(i0);
    Rin = real(Zin);  Xin = imag(Zin);
    % accepted power = incident minus reflected. Using uf.tot*conj(if.tot)
    % instead gives the TOTAL port power, which under-reports efficiency by the
    % mismatch factor.
    pInc = 0.5*real(port.uf.inc(i0) * conj(port.if.inc(i0)));
    pRef = 0.5*real(port.uf.ref(i0) * conj(port.if.ref(i0)));
    pIn  = pInc - pRef;

    % theta over the meridian, phi all the way round: P_rad and Dmax are
    % sphere integrals. Sampling only a couple of phi planes under-reports the
    % radiated power by ~5x and makes any efficiency figure meaningless.
    theta = (0:2:180) * pi/180;
    phi   = (0:5:355) * pi/180;
    nf    = CalcNF2FF(nf2ff, simPath, freq(i0), theta, phi, ...
                      'Mode', 1, 'Center', [0 0 zArm*unit]);

    Dmax_dBi = 10*log10(nf.Dmax(1));
    pRad = nf.P_rad;
    if iscell(pRad); pRad = pRad{1}; end
    pRad = pRad(1);

    % ---- elevation pattern at the horizon (what RANGE actually needs)
    % Dmax is the PEAK directivity and for a horizontal dipole over a plate that
    % peak is near zenith. A ground-level link to a distant gateway runs at
    % grazing elevation, where the same array factor can be a null. Computing
    % range from Dmax therefore overstates it by tens of dB. Extrapolate the
    % pattern to a few milliradians above the horizon instead.
    %
    % E_norm is the RAW |E_theta|^2+|E_phi|^2 field (ReadNF2FF.m), NOT a
    % normalised quantity -- it must be divided by the full-sphere maximum from
    % the same calculation, or every direction reads the same number.
    % Use the main sweep's grid (theta 0:2:180, phi 0:5:355) and index it,
    % so the normalisation is self-consistent.
    [~, iTh] = min(abs(theta - pi/2));           % theta index nearest horizon
    [~, iTh45] = min(abs(theta - pi/4));
    [~, iTh20] = min(abs(theta - (90-20)*pi/180));
    Eall = abs([nf.E_norm{1}]);
    Emax = max(Eall(:));
    % principal cut: phi = 90 deg (broadside of an x-directed dipole)
    [~, iPhi] = min(abs(phi - pi/2));
    Ecut = Eall(:, iPhi);
    gainEl_dBi = Dmax_dBi + 20*log10(max(Ecut / Emax, 1e-6));
    elDeg      = 90 - theta*180/pi;              % elevation from horizon
    % theta runs 0:2:180 so elDeg DECENDS from +90 to -90. interp1 needs an
    % ascending abscissa; flipping is mandatory or every lookup is garbage.
    [elAsc, iAsc] = sort(elDeg);
    gainAsc       = gainEl_dBi(iAsc);

    if isnumeric(pIn) && isnumeric(pRad) && pIn > 0 && isfinite(pRad)
        eff_raw = pRad / pIn;
    else
        eff_raw = NaN;
    end

    % The lumped port is only a few mm long, so calcLumpedPort's wave
    % references are ill-conditioned (|uf.inc| ~ 1e-11 V) and any efficiency
    % taken from them is off by ~9 orders. The reference deck in this repo
    % shows the same defect (0.7% for a PEC radiator).
    %
    % Physics that IS trustworthy here:
    %   * S11 from the port reflection  -> match, hence accepted power
    %   * Dmax from the far field        -> directivity, a shape property
    %   * the far-field pattern normalised to its own peak
    % For a PEC-only model (copper + lossless substrate) radiation efficiency
    % is ~1 by construction, so gain = Dmax. Real efficiency needs the lossy
    % run, and is reported separately as eff_raw for reference only.
    if lossy && isfinite(eff_raw) && eff_raw > 0
        % A lossy model has a real, non-unity radiation efficiency, and the
        % numerator/denominator are both computed from the same port reference
        % so the ratio is meaningful even though the absolute powers are small.
        eff = min(eff_raw, 1);
    else
        eff = 1.0;      % lossless model: no loss mechanism, gain == directivity
    end
    Gain_dBi = Dmax_dBi + 10*log10(max(eff, 1e-6));

    %% ---------------- link budget
    % SX1262-class LoRa at SF12 / BW125: -137 dBm sensitivity. 10 dB margin.
    Ptx_dBm = 14;  Gr_dBi = 2.0;  sens_dBm = -137;  margin_dB = 10;

    % Two ranges, because they answer different questions:
    %   range_peak  uses Dmax -- valid only if the collector is in the beam
    %               (near zenith for a horizontal dipole over the plate)
    %   range_graz  uses the gain at the elevation a distant gateway subtends.
    %               Solve the two-ray budget iteratively, since the elevation
    %               depends on the range you are trying to find.
    budget  = Ptx_dBm + Gain_dBi + Gr_dBi - sens_dBm - margin_dB;
    range_m = 10^((budget - 20*log10(f0) + 147.55)/20);

    Hgw   = 3.0;                      % gateway mast height, m
    dTry  = logspace(1, 6, 400);      % 10 m .. 1000 km
    range_graz = 0;
    gw_gain = -999;
    for k = 1:numel(dTry)
        elK     = atan2(Hgw, dTry(k)) * 180/pi;
        gK      = interp1(elAsc, gainAsc, min(max(elK, elAsc(1)), elAsc(end)));
        budK    = Ptx_dBm + gK + Gr_dBi - sens_dBm - margin_dB;
        % FREE-SPACE ONLY. The FDTD pattern ALREADY contains the plate's
        % specular reflection -- the reflector is in the mesh. Adding a two-ray
        % d^-4 term on top would count the same ground bounce twice and is what
        % produced the old 1.4 km figure. A flat-earth two-ray model is the
        % right tool only when the antenna pattern is a free-space dipole.
        pl = 20*log10(dTry(k)) + 20*log10(f0) - 147.55;
        if budK - pl >= 0
            range_graz = dTry(k);
            gw_gain    = gK;
        end
    end

    fprintf('\n  --- result ---\n');
    fprintf('  S11 @865    %+7.2f dB\n', S11_dB);
    fprintf('  best S11    %+7.2f dB at %.0f MHz\n', S11_best, fRes/1e6);
    fprintf('  Zin         %7.1f %+7.1f j ohm  (target 50)\n', Rin, Xin);
    fprintf('  efficiency  %7.1f %%   (P_rad %.3e / P_in %.3e)\n', ...
            100*eff, pRad, pIn);
    fprintf('  Dmax        %7.2f dBi  (peak, near zenith)\n', Dmax_dBi);
    fprintf('  gain        %7.2f dBi\n', Gain_dBi);
    fprintf('\n  --- elevation pattern (gain toward a distant gateway) ---\n');
    for k = 1:numel(elDeg)
        fprintf('   el %7.2f deg  gain %+7.2f dBi\n', elDeg(k), gainEl_dBi(k));
    end
    fprintf('\n  range (peak direction, FSPL)   %8.0f m  -- optimistic\n', range_m);
    fprintf('  range (grazing, two-ray)      %8.0f m  -- to a %.0f m mast\n', ...
            range_graz, Hgw);
    fprintf('     at that range the elevation gain is %+.1f dBi\n', gw_gain);

    %% ---------------- save
    outDir = fullfile(fileparts(mfilename('fullpath')), '..', 'results');
    if ~exist(outDir, 'dir'); mkdir(outDir); end
    tag = caseName;
    if quick; tag = [caseName '_quick']; end
    tag = sprintf('%s_L%d', tag, round(dipLen));
    if gapEr > 1.0
        tag = sprintf('%s_er%g', tag, gapEr);
    end
    outFile = fullfile(outDir, sprintf('antenna_%s_h%d.json', tag, h_mm));
    fid = fopen(outFile, 'w');
    fprintf(fid, '{\n');
    fprintf(fid, '  "case": "%s", "h_mm": %d, "f0_Hz": %.0f, "quick": %d, "lossy": %d, "gap_er": %.3f,\n', ...
            caseName, h_mm, f0, quick, lossy, gapEr);
    fprintf(fid, '  "S11_dB": %.4f, "S11_best_dB": %.4f, "f_res_Hz": %.0f,\n', ...
            S11_dB, S11_best, fRes);
    fprintf(fid, '  "Rin_ohm": %.4f, "Xin_ohm": %.4f,\n', Rin, Xin);
    fprintf(fid, '  "efficiency": %.6f, "Dmax_dBi": %.4f, "gain_dBi": %.4f,\n', ...
            eff, Dmax_dBi, Gain_dBi);
    fprintf(fid, '  "link_budget_dB": %.2f, "range_m": %.1f,\n', budget, range_m);
    fprintf(fid, '  "range_grazing_m": %.1f, "gw_height_m": %.1f, "grazing_gain_dBi": %.3f,\n', ...
            range_graz, Hgw, gw_gain);
    fprintf(fid, '  "elevation_deg": [');
    for k = 1:numel(elDeg)
        if k > 1; fprintf(fid, ', '); end
        fprintf(fid, '%.2f', elDeg(k));
    end
    fprintf(fid, '],\n  "gain_elevation_dBi": [');
    for k = 1:numel(elDeg)
        if k > 1; fprintf(fid, ', '); end
        fprintf(fid, '%.3f', gainEl_dBi(k));
    end
    fprintf(fid, '],\n');
    fprintf(fid, '  "mesh_cells": %d,\n', nx*ny*nz);

    fprintf(fid, '  "freq_Hz": [');
    for k = 1:numel(freq)
        if k > 1; fprintf(fid, ', '); end
        fprintf(fid, '%.0f', freq(k));
    end
    fprintf(fid, '],\n  "S11_sweep_dB": [');
    for k = 1:numel(S11_all)
        if k > 1; fprintf(fid, ', '); end
        fprintf(fid, '%.3f', S11_all(k));
    end
    fprintf(fid, '],\n');

    % theta is measured from the zenith. A horizontal dipole centred on the
    % origin has its maximum in the broadside plane (phi = 90 deg) and a NULL
    % in the phi = 0 plane, which contains the dipole axis. Export both, and
    % label them, so the broadside curve is the one that gets plotted.
    [~, iPhi0] = min(abs(phi - 0));
    [~, iPhiB] = min(abs(phi - pi/2));

    fprintf(fid, '  "theta_deg": [');
    for k = 1:numel(theta)
        if k > 1; fprintf(fid, ', '); end
        fprintf(fid, '%.1f', theta(k)*180/pi);
    end
    fprintf(fid, '],\n');

    % elevation cuts in dBi, normalised to the global peak
    Eall = [];
    for fld = {'E_norm', 'E_theta'}
        if isfield(nf, fld{1})
            E = nf.(fld{1});
            if iscell(E); E = E{1}; end
            Eall = abs(E).^2;
            break;
        end
    end

    function write_cut(fid, name, col, Eall, Dmax_dBi, theta)
        if isempty(Eall)
            fprintf(fid, '  "%s": [],\n', name); return;
        end
        c = Eall(:, col);
        c = 10*log10(c / max(Eall(:)) + 1e-30) + Dmax_dBi;
        fprintf(fid, '  "%s": [', name);
        for k = 1:numel(c)
            if k > 1; fprintf(fid, ', '); end
            fprintf(fid, '%.3f', c(k));
        end
        fprintf(fid, '],\n');
    end

    write_cut(fid, 'gain_cut_broadside_dBi', iPhiB, Eall, Dmax_dBi, theta);
    write_cut(fid, 'gain_cut_axis_dBi',      iPhi0, Eall, Dmax_dBi, theta);
    fprintf(fid, '  "cut_plane_broadside_deg": 90,\n');
    fprintf(fid, '  "cut_plane_axis_deg": 0\n}\n');
    fclose(fid);
    fprintf('\n  wrote %s\n\n', outFile);
end

% ---------------------------------------------------------------- helpers
function L = grade_out(seedLines, dom, dSeed, ratio, dMax)
% Keep every seed line exactly, then add geometrically growing steps outward to
% +-dom: fine near the antenna, capped at dMax in the air. This replaces
% SmoothMeshLines, which would subdivide the whole domain uniformly.
    L = seedLines(:)';

    p = max(seedLines);  d = dSeed;
    while p < dom - 1e-9
        d = min(d * ratio, dMax);
        p = p + d;
        if p > dom; p = dom; end
        L(end+1) = p;
    end

    p = min(seedLines);  d = dSeed;
    while p > -dom + 1e-9
        d = min(d * ratio, dMax);
        p = p - d;
        if p < -dom; p = -dom; end
        L(end+1) = p;
    end

    L = unique(round(L * 1e6) / 1e6);
end
