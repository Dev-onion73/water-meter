% a0_fdtd_validate.m
% Reconcile the openEMS A0 model against the validated MoM A0.
%
% Two FDTD cases are run:
%   raw    - 210 mm monopole, no loading coil  (compare with MoM raw)
%   loaded - with the 39.9 nH base coil        (compare with MoM A0)
%
% Diagnostics print every power term so the efficiency normalisation can be
% checked: a PEC antenna must return radiated/accepted close to 1.

function a0_fdtd_validate()

    addpath('/home/Monke/opt/openEMS/share/CSXCAD/matlab');
    addpath('/home/Monke/opt/openEMS/share/openEMS/matlab');
    setenv('PATH', ['/home/Monke/opt/openEMS/bin:' getenv('PATH')]);

    cfg = project_config();
    f0 = cfg.f0;

    fprintf('MoM reference: raw Z = 59.5 - j217.2, S11 = -0.98 dB\n');
    fprintf('               loaded Z = 59.5 + j0.0,  S11 = -21.23 dB, gain 2.09 dBi\n\n');

    for withCoil = [false true]
        if withCoil
            tag = 'loaded';
        else
            tag = 'raw';
        end
        fprintf('=== FDTD %s ===\n', tag);
        t0 = tic;
        run_case(f0, withCoil, false, tag);
        fprintf('  runtime %.1f s\n\n', toc(t0));
    end
end

function run_case(f0, withCoil, withRadome, tag)

    unit = 1e-3;

    FDTD = InitFDTD('EndCriteria', 1e-4);
    FDTD = SetGaussExcite(FDTD, f0, 2e8);
    FDTD = SetBoundaryCond(FDTD, ...
        {'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8'});

    CSX = InitCSX();
    CSX = AddMetal(CSX, 'metal');
    CSX = AddBox(CSX, 'metal', 10, [-60 -60 -1], [60 60 0]);

    % Feed occupies z = 0..2 (port) and 2..4 (coil). The wire starts at 4 mm,
    % so the top of the wire is placed at 210 mm to keep the total height equal
    % to the MoM antenna.
    if withCoil
        CSX = AddLumpedElement(CSX, 'coil', 'z', 'L', 39.9e-9, 'LEtype', 1);
        CSX = AddBox(CSX, 'coil', 6, [-1 -1 2], [1 1 4]);
        zWire = 4;
    else
        zWire = 2;   % raw case: wire connects straight to the port
    end
    CSX = AddCylinder(CSX, 'metal', 10, [0 0 zWire], [0 0 210], 1.0);

    if withRadome
        CSX = AddMaterial(CSX, 'radome');
        CSX = SetMaterialProperty(CSX, 'radome', 'Epsilon', 2.5, ...
            'Mue', 1, 'Kappa', 1.2e-3);
        CSX = AddCylinder(CSX, 'radome', 4, [0 0 0], [0 0 215], 5.0);
    end

    [CSX, port] = AddLumpedPort(CSX, 5, 1, 50, [0 0 0], [0 0 2], ...
        [0 0 1], true);

    % 1 mm cells across the axis so the 1 mm-radius wire is actually sampled;
    % a 2 mm cell grid leaves it with no filled cells at all.
    % Mesh following the openEMS Patch_Antenna example: lines only over the
    % structure, SmoothMeshLines fills the gaps, AddPML appends the boundary
    % layer as equidistant cells.
    max_res = 299792458 / (f0 + 2e8) / unit / 20;

    mesh.x = SmoothMeshLines([-60 -5 -1 0 1 5 60], max_res, 1.4);
    mesh.y = SmoothMeshLines([-60 -5 -1 0 1 5 60], max_res, 1.4);
    mesh.z = SmoothMeshLines([-5 0 1 2 3 4 6 210 215 220 230], max_res, 1.4);
    mesh = AddPML(mesh, [8 8 8 8 8 8]);
    CSX = DefineRectGrid(CSX, unit, mesh);

    [CSX, nf2ff] = CreateNF2FFBox(CSX, 'nf2ff', ...
        [-100 -100 -20], [100 100 240]);

    simPath = fullfile(tempdir, ['a0_val_' tag]);
    if exist(simPath, 'dir')
        rmdir(simPath, 's');
    end
    mkdir(simPath);

    WriteOpenEMS(fullfile(simPath, 'model.xml'), FDTD, CSX);
    RunOpenEMS(simPath, 'model.xml', ...
        '--engine=multithreaded --numThreads=8', struct('Silent', 1));

    freq = linspace(0.80e9, 0.93e9, 27);
    for nm = {port.U_filename, port.I_filename}
        copyfile(fullfile(simPath, nm{1}), fullfile(simPath, [nm{1} '.txt']));
    end
    port.U_filename = [port.U_filename '.txt'];
    port.I_filename = [port.I_filename '.txt'];
    port = calcLumpedPort(port, simPath, freq, 'RefImpedance', 50);

    [~, i0] = min(abs(freq - f0));

    s11 = port.uf.ref ./ port.uf.inc;
    s11_db = 20 * log10(abs(s11(i0)));
    zin = port.uf.tot(i0) ./ port.if.tot(i0);

    z0 = 50;
    pInc = abs(port.uf.inc(i0))^2 / (2 * z0);
    pRef = abs(port.uf.ref(i0))^2 / (2 * z0);
    pTot = 0.5 * real(port.uf.tot(i0) * conj(port.if.tot(i0)));

    % Full sphere: P_rad is integrated over the sampled directions, so a
    % two-plane cut returns a small fraction of the true radiated power.
    nf2ff = CalcNF2FF(nf2ff, simPath, freq(i0), ...
        (0:5:180) * pi / 180, (0:5:355) * pi / 180, ...
        'Mode', 1, 'Center', [0 0 105]);
    % nf2ff.Prad is the total radiated power; nf2ff.P_rad is a different
    % quantity and gives nonsense in an efficiency ratio.
    pRad = nf2ff.Prad;
    if iscell(pRad)
        pRad = pRad{1};
    end
    pRad = pRad(1);

    fprintf('  S11 %6.2f dB   Z = %7.1f %+8.1fj\n', s11_db, real(zin), imag(zin));
    fprintf('  P_inc %.4g  P_ref %.4g  P_tot %.4g  P_rad %.4g\n', ...
        pInc, pRef, pTot, pRad);
    fprintf('  ratios: rad/inc %.4f   rad/tot %.4f   tot/inc %.4f\n', ...
        pRad / pInc, pRad / pTot, pTot / pInc);
    fprintf('  Dmax %.2f dBi\n', 10 * log10(nf2ff.Dmax(1)));
end
