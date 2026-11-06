% run_candidate.m
% One candidate end to end: design, sweep, metrics, data files, acceptance check.
%
%   run_candidate('A0')
%   run_candidate('A1')
%   run_candidate('A1-ideal')

function model = run_candidate(id, opts)

    if nargin < 2
        opts = struct();
    end

    cfg = project_config();
    ensure_dirs(cfg);

    fprintf('\n=== %s ===\n', id);

    switch upper(id)
        case 'A0'
            [ant, info] = design_a0();
        case 'A1'
            [ant, info] = design_a1('fr4', opts);
        case 'A1-IDEAL'
            % Same geometry as the tuned A1, dielectric loss removed. This is
            % the upper bound that separates material loss from geometry.
            S = load(fullfile(cfg.paths.designs, 'A1.mat'));
            opts.fixed_geometry = struct('length', S.info.length, ...
                'width', S.info.width, 'feed', S.info.feed);
            [ant, info] = design_a1('ideal', opts);
            info.id = 'A1-ideal';
            info.label = 'Linearly polarised patch, lossless dielectric';
        case 'A1-32'
            [ant, info] = design_a1('fr4_32', opts);
            info.id = 'A1-32';
        case 'A1-AIR'
            % Suspended patch: same design intent as A1, but the dielectric
            % between patch and ground is air. The patch grows to roughly
            % lambda/2 in air, so the ground is enlarged to match.
            opts.ground = [0.30 0.25];
            opts.width = 0.100;
            opts.length_offsets = [-0.01 0 0.015 0.03];
            opts.feed_fractions = [0.14 0.18 0.22 0.26];
            [ant, info] = design_a1('air', opts);
            info.id = 'A1-air';
            info.label = 'Suspended patch, 10 mm air gap, 100 mm wide';
        case 'A1-STANDS'
            % Same patch and feed as A1-air, held off the ground plane by four
            % insulating posts. The posts are homogenised into an effective
            % medium; the toolbox cannot model discrete standoffs.
            opts = fixed_from_air(cfg, opts);
            [ant, info] = design_a1('stands', opts);
            info.id = 'A1-stands';
            info.label = 'Suspended patch on 4 insulating standoffs';
        case 'A1-FOAM'
            opts = fixed_from_air(cfg, opts);
            [ant, info] = design_a1('foam', opts);
            info.id = 'A1-foam';
            info.label = 'Patch with a 10 mm foam spacer';
        case 'A1-INSULATOR'
            opts = fixed_from_air(cfg, opts);
            [ant, info] = design_a1('ptfe', opts);
            info.id = 'A1-insulator';
            info.label = 'Patch with a 10 mm PTFE insulator';
        case 'A1-REAL'
            % The buildable version: standoff air gap, real copper.
            opts = fixed_from_air(cfg, opts);
            opts.conductor = 'Copper';
            [ant, info] = design_a1('stands', opts);
            info.id = 'A1-real';
            info.label = 'Standoff air gap, copper conductor';
            info.conductor = 'Copper';
        case 'A1-REAL-CARRIER'
            % Copper plus the 0.8 mm FR4 carrier it is actually printed on,
            % homogenised into the 10 mm gap.
            opts = fixed_from_air(cfg, opts);
            opts.conductor = 'Copper';
            [ant, info] = design_a1('carrier', opts);
            info.id = 'A1-real-carrier';
            info.label = 'Copper on 0.8 mm FR4 carrier over a 10 mm air gap';
            info.conductor = 'Copper';
        case 'A1-REAL-TUNED'
            % The carrier lowers resonance by ~17 MHz at the A1-air length, so
            % this variant retunes length and feed from the analytic start
            % instead of inheriting the air geometry.
            opts.conductor = 'Copper';
            opts.ground = [0.30 0.25];
            opts.width = 0.100;
            opts.length_offsets = [-0.02 0 0.02];
            opts.feed_fractions = [0.18 0.21 0.24 0.27];
            [ant, info] = design_a1('carrier', opts);
            info.id = 'A1-real-tuned';
            info.label = 'Copper on FR4 carrier, retuned for 865 MHz';
            info.conductor = 'Copper';
        case 'A1-DIY'
            % Worst case: no PCB. Copper tape on a 10 mm foam slab over a metal
            % ground plate. Retuned from the analytic start because foam shifts
            % resonance down by ~15 MHz at the air-tuned length.
            opts.conductor = 'Copper';
            opts.ground = [0.30 0.25];
            opts.width = 0.100;
            opts.length_offsets = [-0.03 -0.015 0 0.015];
            opts.feed_fractions = [0.18 0.21 0.24 0.27];
            [ant, info] = design_a1('foam', opts);
            info.id = 'A1-diy';
            info.label = 'DIY: copper tape on 10 mm foam, no PCB';
            info.conductor = 'Copper';
        otherwise
            error('run_candidate:id', 'Candidate "%s" not implemented yet.', id);
    end

    info.id = id;

    sw = sweep_s11(ant, cfg);
    metrics = pattern_metrics(ant, cfg);

    write_s11(fullfile(cfg.paths.data, [id '_s11.csv']), sw);
    write_metrics(fullfile(cfg.paths.data, [id '_metrics.csv']), metrics);

    model.id = id;
    model.info = info;
    model.ant = ant;
    model.sweep = sw;
    model.metrics = metrics;
    model.accept = acceptance(model, cfg);
    accept = model.accept; %#ok<NASGU> saved for the figure pass

    save(fullfile(cfg.paths.designs, [id '.mat']), 'ant', 'info', 'sw', ...
        'metrics', 'accept', '-v7');

    if ~isfield(opts, 'plot') || opts.plot
        plot_candidate(model, cfg);
    end

    print_summary(model, cfg);
end

function ensure_dirs(cfg)

    d = {cfg.paths.designs, cfg.paths.data, cfg.paths.figures, cfg.paths.reports};
    for k = 1:numel(d)
        if ~exist(d{k}, 'dir')
            mkdir(d{k});
        end
    end
end

function write_s11(path, s)

    fid = fopen(path, 'w');
    fprintf(fid, 'frequency_Hz,s11_dB,vswr\n');
    for k = 1:numel(s.frequencies)
        fprintf(fid, '%.6f,%.6f,%.6f\n', s.frequencies(k), s.s11_db(k), s.vswr(k));
    end
    fclose(fid);
end

function write_metrics(path, m)

    fid = fopen(path, 'w');
    fprintf(fid, 'frequency_Hz,gain_dBi,efficiency,hpbw_deg,peak_el_deg\n');
    fprintf(fid, '%.6f,%.6f,%.6f,%.6f,%.6f\n', m.frequencies, ...
        m.peak_gain_dbi, m.eff, m.hpbw_deg, m.peak_el_deg);
    fclose(fid);
end

function opts = fixed_from_air(cfg, opts)

    % Hold the tuned A1-air geometry so the only variable is the gap medium.
    S = load(fullfile(cfg.paths.designs, 'A1-air.mat'));
    opts.fixed_geometry = struct('length', S.info.length, ...
        'width', S.info.width, 'feed', S.info.feed);
    opts.ground = S.info.ground;
end

function a = acceptance(model, cfg)

    s = model.sweep;
    a.s11_db = zeros(1, numel(cfg.frequencies));
    for k = 1:numel(cfg.frequencies)
        a.s11_db(k) = s.s11_at(cfg.frequencies(k));
    end

    a.bandwidth_hz = s.bandwidth_hz;
    a.eff = model.metrics.eff;
    a.gain_dbi = model.metrics.peak_gain_dbi;

    if strcmpi(model.id, 'A0')
        % A0 is judged against its datasheet, not the patch thresholds.
        a.reference = true;
        a.vswr_max = 1.5;
        a.s11_limit_db = 20 * log10((a.vswr_max - 1) / (a.vswr_max + 1));
        a.s11_pass = all(a.s11_db <= a.s11_limit_db);
        a.gain_ref_dbi = 2.2;
        a.gain_tol_dbi = 0.5;
        a.gain_pass = abs(a.gain_dbi - a.gain_ref_dbi) <= a.gain_tol_dbi;
        a.bandwidth_pass = NaN;
        a.eff_pass = NaN;
    else
        a.reference = false;
        a.s11_pass = all(a.s11_db <= cfg.accept.s11_db);
        a.bandwidth_pass = s.bandwidth_hz >= cfg.accept.bandwidth_hz;

        if isfield(model.info, 'substrate') && strcmpi(model.info.substrate, 'ideal')
            limit = cfg.accept.eff_ideal;
        else
            limit = cfg.accept.eff_fr4;
        end
        a.eff_limit = limit;
        a.eff_pass = a.eff >= limit;
    end
end

function print_summary(m, cfg)

    a = m.accept;

    if a.reference
        fprintf('  S11 at 865/866/867: %.2f / %.2f / %.2f dB (VSWR<1.5 needs %.1f)  -> %s\n', ...
            a.s11_db(1), a.s11_db(2), a.s11_db(3), a.s11_limit_db, pass(a.s11_pass));
        fprintf('  peak gain: %.2f dBi vs datasheet %.1f dBi (tol %.1f)  -> %s\n', ...
            a.gain_dbi, a.gain_ref_dbi, a.gain_tol_dbi, pass(a.gain_pass));
        fprintf('  HPBW: %.0f deg (datasheet 25 deg), peak elevation %.0f deg\n', ...
            m.metrics.hpbw_deg, m.metrics.peak_el_deg);
        return;
    end

    fprintf('  S11 at 865/866/867: %.2f / %.2f / %.2f dB  -> %s\n', ...
        a.s11_db(1), a.s11_db(2), a.s11_db(3), pass(a.s11_pass));
    fprintf('  -10 dB bandwidth: %.2f MHz (need %.1f) -> %s\n', ...
        a.bandwidth_hz / 1e6, cfg.accept.bandwidth_hz / 1e6, ...
        pass(a.bandwidth_pass));
    fprintf('  efficiency @865: %.3f (need %.2f) -> %s\n', ...
        a.eff, a.eff_limit, pass(a.eff_pass));
    fprintf('  peak gain: %.2f dBi, HPBW %.1f deg\n', ...
        a.gain_dbi, m.metrics.hpbw_deg);
end

function s = pass(tf)
    if tf
        s = 'PASS';
    else
        s = 'FAIL';
    end
end
