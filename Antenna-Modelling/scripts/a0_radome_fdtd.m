% a0_radome_fdtd.m
% A0 in a full-wave FDTD model, with and without the plastic radome.
%
% The Antenna Toolbox cannot put a dielectric shell around a wire, so the
% datasheet housing (210 x 10 mm plastic tube) is modelled here instead.
% This is also the first real 3D solve in the project and a rehearsal for S2.
%
% Geometry (mm): 120 x 120 ground at z = 0, 2 mm wire from z = 2 to 210,
% radome tube radius 5 mm from z = 0 to 215.
% Radome material is an assumption: ABS/PC class, eps_r 2.5, tan_delta 0.01.

function a0_radome_fdtd()

    addpath('/home/Monke/opt/openEMS/share/CSXCAD/matlab');
    addpath('/home/Monke/opt/openEMS/share/openEMS/matlab');
    setenv('PATH', ['/home/Monke/opt/openEMS/bin:' getenv('PATH')]);

    cfg = project_config();
    f0 = cfg.f0;

    results = {};

    for withRadome = [false true]
        tag = 'bare';
        if withRadome
            tag = 'radome';
        end
        fprintf('\n=== A0 FDTD: %s ===\n', tag);
        t0 = tic;
        r = run_case(f0, withRadome, tag);
        r.tag = tag;
        r.runtime_s = toc(t0);
        results{end+1} = r; %#ok<AGROW>
        fprintf('  runtime %.1f s\n', r.runtime_s);
    end

    fprintf('\n%-8s %8s %8s %8s %8s %8s\n', ...
        'case', 'S11dB', 'Rin', 'Xin', 'eff', 'Dmax');
    for k = 1:numel(results)
        r = results{k};
        fprintf('%-8s %8.2f %8.1f %8.1f %8.3f %8.2f\n', ...
            r.tag, r.s11_db, r.rin, r.xin, r.eff, r.dir_dbi);
    end

    out = fullfile(cfg.paths.data, 'A0_fdtd_radome.csv');
    fid = fopen(out, 'w');
    fprintf(fid, 'case,s11_dB,rin_ohm,xin_ohm,eff,dmax_dBi,runtime_s\n');
    for k = 1:numel(results)
        r = results{k};
        fprintf(fid, '%s,%.4f,%.2f,%.2f,%.4f,%.4f,%.1f\n', ...
            r.tag, r.s11_db, r.rin, r.xin, r.eff, r.dir_dbi, r.runtime_s);
    end
    fclose(fid);
    fprintf('wrote %s\n', out);
end

function r = run_case(f0, withRadome, tag)

    unit = 1e-3;

    FDTD = InitFDTD('EndCriteria', 1e-4);
    FDTD = SetGaussExcite(FDTD, f0, 2e8);
    FDTD = SetBoundaryCond(FDTD, ...
        {'PML_4', 'PML_4', 'PML_4', 'PML_4', 'PML_4', 'PML_4'});

    CSX = InitCSX();

    % Ground plane and wire, both PEC
    CSX = AddMetal(CSX, 'metal');
    CSX = AddBox(CSX, 'metal', 10, [-60 -60 -1], [60 60 0]);
    CSX = AddCylinder(CSX, 'metal', 10, [0 0 4], [0 0 210], 1.0);

    % Base loading coil of the rubber duck: 39.9 nH, the same value the MoM
    % A0 uses, placed in series with the feed.
    CSX = AddLumpedElement(CSX, 'coil', 'z', 'L', 39.9e-9, 'LEtype', 1);
    CSX = AddBox(CSX, 'coil', 6, [-1 -1 2], [1 1 4]);

    % Plastic housing: eps_r 2.5, tan_delta 0.01 at 865 MHz -> kappa ~1.2e-3 S/m
    if withRadome
        CSX = AddMaterial(CSX, 'radome');
        CSX = SetMaterialProperty(CSX, 'radome', 'Epsilon', 2.5, ...
            'Mue', 1, 'Kappa', 1.2e-3);
        CSX = AddCylinder(CSX, 'radome', 4, [0 0 0], [0 0 215], 5.0);
    end

    % Feed: 2 mm gap at the base, 50 ohm lumped port
    [CSX, port] = AddLumpedPort(CSX, 5, 1, 50, [0 0 0], [0 0 2], ...
        [0 0 1], true);

    % Mesh: graded by hand. AutoSmoothMeshLines is broken under R2026b
    % (its unique() call fails), so the lines are written out here.
    near = [0 2 5 10 20 40 60];
    far = 80:20:200;
    side = [-fliplr(far) -fliplr(near(2:end)) near far];

    mesh.x = side;
    mesh.y = side;
    mesh.z = [-100 -80 -60 -40 -20 -1 0 2 4 5 10 20 40 60 80 100 120 ...
        140 160 180 200 210 215 225 245 265 285 305 325 345 365 385 405];
    CSX = DefineRectGrid(CSX, unit, mesh);

    % Near-to-far-field box encloses wire and radome
    [CSX, nf2ff] = CreateNF2FFBox(CSX, 'nf2ff', ...
        [-70 -70 -10], [70 70 230]);

    simPath = fullfile(tempdir, ['a0_fdtd_' tag]);
    if exist(simPath, 'dir')
        rmdir(simPath, 's');
    end
    mkdir(simPath);

    WriteOpenEMS(fullfile(simPath, 'model.xml'), FDTD, CSX);
    RunOpenEMS(simPath, 'model.xml', ...
        '--engine=multithreaded --numThreads=8', struct('Silent', 1));

    freq = linspace(0.80e9, 0.93e9, 27);

    % MATLAB R2026b will not load an extensionless file, and openEMS writes
    % port_ut1 / port_it1 with no extension. Give the reader .txt copies.
    for nm = {port.U_filename, port.I_filename}
        copyfile(fullfile(simPath, nm{1}), fullfile(simPath, [nm{1} '.txt']));
    end
    port.U_filename = [port.U_filename '.txt'];
    port.I_filename = [port.I_filename '.txt'];

    port = calcLumpedPort(port, simPath, freq, 'RefImpedance', 50);

    s11 = port.uf.ref ./ port.uf.inc;
    [~, i0] = min(abs(freq - f0));
    r.s11_db = 20 * log10(abs(s11(i0)));

    zin = port.uf.tot(i0) ./ port.if.tot(i0);
    r.rin = real(zin);
    r.xin = imag(zin);

    theta = [-90:2:90] * pi / 180;
    phi = [0 90] * pi / 180;
    nf2ff = CalcNF2FF(nf2ff, simPath, freq(i0), theta, phi, ...
        'Mode', 1, 'Center', [0 0 105]);

    r.dir_dbi = 10 * log10(nf2ff.Dmax(1));

    pIn = 0.5 * real(port.uf.tot(i0) * conj(port.if.tot(i0)));
    pRad = nf2ff.P_rad;
    if iscell(pRad)
        pRad = pRad{1};
    end
    pRad = pRad(1);
    if isnumeric(pIn) && isnumeric(pRad) && pIn > 0
        r.eff = pRad / pIn;
    else
        r.eff = NaN;
        fprintf('  eff skipped: pRad is %s, pIn is %s\n', ...
            class(pRad), class(pIn));
    end

    r.freq = freq;
    r.s11 = s11;
end
