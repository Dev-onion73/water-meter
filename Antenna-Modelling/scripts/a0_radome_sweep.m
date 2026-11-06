% a0_radome_sweep.m
% Plastic-housing sensitivity for A0: permittivity and loss tangent.
%
% The housing is the datasheet's 210 x phi10 mm tube, modelled as a solid
% cylinder of radius 5 mm around the 2 mm wire. Material values are
% assumptions; this sweep shows how much they matter.
%
% Efficiency is reported relative to the bare PEC case, which removes the
% systematic near-field truncation bias of the NF2FF box (the bare case
% measures Prad/Pacc = 0.59 rather than 1.0).

function a0_radome_sweep()

    addpath('/home/Monke/opt/openEMS/share/CSXCAD/matlab');
    addpath('/home/Monke/opt/openEMS/share/openEMS/matlab');
    setenv('PATH', ['/home/Monke/opt/openEMS/bin:' getenv('PATH')]);

    cfg = project_config();
    f0 = cfg.f0;

    cases = {
        NaN   NaN   'bare'
        2.0   0.010 'eps2.0_td0.010'
        2.5   0.005 'eps2.5_td0.005'
        2.5   0.010 'eps2.5_td0.010'
        2.5   0.020 'eps2.5_td0.020'
        3.0   0.010 'eps3.0_td0.010'
    };

    res = {};
    for k = 1:size(cases, 1)
        epsR = cases{k, 1};
        tanD = cases{k, 2};
        tag = cases{k, 3};
        fprintf('\n=== %s ===\n', tag);
        t0 = tic;
        r = run_case(f0, epsR, tanD, tag);
        r.eps = epsR;
        r.tand = tanD;
        r.tag = tag;
        r.runtime_s = toc(t0);
        res{end+1} = r; %#ok<AGROW>
    end

    base = res{1};
    fprintf('\n%-18s %7s %7s %7s %7s %7s %7s\n', ...
        'case', 'S11dB', 'fmin', 'Dmax', 'Prad/P', 'eff_rel', 'S11min');
    for k = 1:numel(res)
        r = res{k};
        fprintf('%-18s %7.2f %7.1f %7.2f %7.3f %7.3f %7.2f\n', ...
            r.tag, r.s11_db, r.f_min / 1e6, r.dir_dbi, r.ratio, ...
            r.ratio / base.ratio, r.s11_min_db);
    end

    out = fullfile(cfg.paths.data, 'A0_radome_sweep.csv');
    fid = fopen(out, 'w');
    fprintf(fid, 'case,eps_r,tan_delta,s11_865_dB,f_min_MHz,s11_min_dB,');
    fprintf(fid, 'Dmax_dBi,prad_ratio,eff_relative,runtime_s\n');
    for k = 1:numel(res)
        r = res{k};
        fprintf(fid, '%s,%.3f,%.4f,%.3f,%.2f,%.3f,%.3f,%.4f,%.4f,%.1f\n', ...
            r.tag, r.eps, r.tand, r.s11_db, r.f_min / 1e6, r.s11_min_db, ...
            r.dir_dbi, r.ratio, r.ratio / base.ratio, r.runtime_s);
    end
    fclose(fid);
    fprintf('\nwrote %s\n', out);
end

function r = run_case(f0, epsR, tanD, tag)

    unit = 1e-3;
    withRadome = ~isnan(epsR);

    FDTD = InitFDTD('EndCriteria', 1e-4);
    FDTD = SetGaussExcite(FDTD, f0, 2e8);
    FDTD = SetBoundaryCond(FDTD, ...
        {'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8'});

    CSX = InitCSX();
    CSX = AddMetal(CSX, 'metal');
    CSX = AddBox(CSX, 'metal', 10, [-60 -60 -1], [60 60 0]);

    CSX = AddLumpedElement(CSX, 'coil', 'z', 'L', 39.9e-9, 'LEtype', 1);
    CSX = AddBox(CSX, 'coil', 6, [-1 -1 2], [1 1 4]);
    CSX = AddCylinder(CSX, 'metal', 10, [0 0 4], [0 0 210], 1.0);

    if withRadome
        kappa = 2 * pi * f0 * 8.8541878128e-12 * epsR * tanD;
        CSX = AddMaterial(CSX, 'radome');
        CSX = SetMaterialProperty(CSX, 'radome', 'Epsilon', epsR, ...
            'Mue', 1, 'Kappa', kappa);
        CSX = AddCylinder(CSX, 'radome', 4, [0 0 0], [0 0 215], 5.0);
    end

    [CSX, port] = AddLumpedPort(CSX, 5, 1, 50, [0 0 0], [0 0 2], ...
        [0 0 1], true);

    max_res = 299792458 / (f0 + 2e8) / unit / 20;
    mesh.x = SmoothMeshLines([-60 -5 -1 0 1 5 60], max_res, 1.4);
    mesh.y = SmoothMeshLines([-60 -5 -1 0 1 5 60], max_res, 1.4);
    mesh.z = SmoothMeshLines([-5 0 1 2 3 4 6 210 215 220 230], max_res, 1.4);
    mesh = AddPML(mesh, [8 8 8 8 8 8]);
    CSX = DefineRectGrid(CSX, unit, mesh);

    [CSX, nf2ff] = CreateNF2FFBox(CSX, 'nf2ff', ...
        [-100 -100 -20], [100 100 240]);

    simPath = fullfile(tempdir, ['a0_sw_' tag]);
    if exist(simPath, 'dir')
        rmdir(simPath, 's');
    end
    mkdir(simPath);

    WriteOpenEMS(fullfile(simPath, 'model.xml'), FDTD, CSX);
    RunOpenEMS(simPath, 'model.xml', ...
        '--engine=multithreaded --numThreads=8', struct('Silent', 1));

    freq = linspace(0.78e9, 0.95e9, 35);
    for nm = {port.U_filename, port.I_filename}
        copyfile(fullfile(simPath, nm{1}), fullfile(simPath, [nm{1} '.txt']));
    end
    port.U_filename = [port.U_filename '.txt'];
    port.I_filename = [port.I_filename '.txt'];
    port = calcLumpedPort(port, simPath, freq, 'RefImpedance', 50);

    [~, i0] = min(abs(freq - f0));
    s11 = port.uf.ref ./ port.uf.inc;
    s11_db = 20 * log10(abs(s11));
    [sMin, iMin] = min(s11_db);

    r.s11_db = s11_db(i0);
    r.s11_min_db = sMin;
    r.f_min = freq(iMin);

    zin = port.uf.tot(i0) ./ port.if.tot(i0);
    r.rin = real(zin);
    r.xin = imag(zin);

    pAcc = 0.5 * real(port.uf.tot(i0) * conj(port.if.tot(i0)));

    nf2ff = CalcNF2FF(nf2ff, simPath, freq(i0), ...
        (0:5:180) * pi / 180, (0:5:355) * pi / 180, ...
        'Mode', 1, 'Center', [0 0 105]);
    pRad = nf2ff.Prad;
    if iscell(pRad)
        pRad = pRad{1};
    end
    pRad = pRad(1);

    r.dir_dbi = 10 * log10(nf2ff.Dmax(1));
    r.ratio = pRad / pAcc;
end
