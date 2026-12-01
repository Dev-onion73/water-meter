function build_full_pit_433_meshes(pilotOnly)
% Mesh-only driver with live terminal progress, ETA, detailed log and
% completion-triggered shutdown.
%
%   build_full_pit_433_meshes(true)   % two pilots, no shutdown
%   FULL_PIT_AUTO_SHUTDOWN=1 build_full_pit_433_meshes(false)
%
% Shutdown only occurs after all 774 cases pass. The command must run as root.

    if nargin < 1 || isempty(pilotOnly), pilotOnly = true; end
    root = '/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Full-Pit-Run-433';
    if ~exist(root, 'dir'), mkdir(root); end

    if pilotOnly
        cases = make_pilot_cases();
        manifest = fullfile(root, 'MANIFEST-pilot.csv');
        logPath = fullfile(root, 'pilot-detailed.log');
        autoShutdown = false;
    else
        cases = make_all_cases();
        manifest = fullfile(root, 'MANIFEST.csv');
        logPath = fullfile(root, 'full-build-detailed.log');
        autoShutdown = strcmp(getenv('FULL_PIT_AUTO_SHUTDOWN'), '1');
    end

    total = numel(cases);
    fid = fopen(manifest, 'w');
    logfid = fopen(logPath, 'w');
    fprintf(fid, 'pit,variant,soil,external_concrete,pit_concrete,ground_mm,patch_mm,cells,mesh_mb,audit,notes\n');
    log_event(logfid, sprintf('START total=%d auto_shutdown=%d log=%s', ...
        total, autoShutdown, logPath));

    startTime = clock;
    completed = 0;
    failed = 0;
    for i = 1:total
        c = cases(i);
        label = case_label(c);
        draw_progress(completed, total, label, startTime, logfid);
        log_event(logfid, sprintf('CASE %d/%d %s', i, total, label));

        outDir = fullfile(root, c.pDir, c.soil);
        if strcmpi(c.soil, 'C1')
            outDir = fullfile(outDir, c.ext, c.pit);
        else
            outDir = fullfile(outDir, c.pit);
        end
        if ~exist(outDir, 'dir'), mkdir(outDir); end

        t0 = tic;
        ok = build_one(c, outDir, logfid);
        dt = toc(t0);
        completed = i;

        mesh = fullfile(outDir, 'meshes', [dir_stem(c) '.msh']);
        d = dir(mesh);
        if isempty(d), mb = 0; else, mb = d.bytes/1e6; end
        if ok
            log_event(logfid, sprintf('CASE_OK %d/%d %s mesh=%.1fMB case_s=%.1f elapsed_s=%.1f', ...
                i, total, label, mb, dt, etime(clock, startTime)));
        else
            failed = failed + 1;
            log_event(logfid, sprintf('CASE_FAIL %d/%d %s mesh=%.1fMB elapsed_s=%.1f; skipped', ...
                i, total, label, mb, etime(clock, startTime)));
            fprintf('\nSKIP audit-failed case: %s\n', label);
        end
        write_manifest_row(fid, c, outDir, ok);
    end

    draw_progress(total, total, sprintf('COMPLETE %d passed / %d failed', total-failed, failed), ...
        startTime, logfid);
    fprintf('\n');
    log_event(logfid, sprintf('COMPLETE total=%d passed=%d failed=%d elapsed_s=%.1f manifest=%s', ...
        total, total-failed, failed, etime(clock, startTime), manifest));
    fclose(fid);

    if autoShutdown && failed == 0
        log_event(logfid, 'AUTO_SHUTDOWN: all cases passed; syncing and shutting down');
        fclose(logfid);
        system('sync');
        st = system('shutdown -h now');
        if st ~= 0
            fprintf(2, 'shutdown command failed with status %d\n', st);
        end
    else
        if failed > 0
            log_event(logfid, 'DONE WITH FAILURES: no shutdown; inspect failed audits');
        else
            log_event(logfid, 'DONE: shutdown not requested');
        end
        fclose(logfid);
    end
end

% ---------------------------------------------------------------- case lists

function cases = make_pilot_cases()
    cases = empty_cases();
    cases(end+1) = make_case('R1','R1','','S2','','C-N',0.200);
    cases(end+1) = make_case('R1','R1','','C1','C-D','C-W',0.200);
end

function cases = make_all_cases()
    pits = {
        'R1',   'R1',   '',      0.480
        'R2-01','R2',   'R2-01', 0.500
        'R2-04','R2',   'R2-04', 0.500
        'A1',   'A1',   '',      0.580
        'I1',   'I1',   '',      1.480
    };
    soils = {'S1','S2','S3','C1'};
    conc  = {'C-D','C-N','C-W'};
    cases = empty_cases();
    for a = 1:size(pits,1)
        pDir = pits{a,1}; pId = pits{a,2}; variant = pits{a,3}; top = pits{a,4};
        zlist = 0:0.100:top;
        if abs(zlist(end)-top) > 1e-9, zlist(end+1) = top; end
        for b = 1:numel(soils)
            soil = soils{b};
            if strcmpi(soil,'C1')
                for e = 1:numel(conc)
                    for c = 1:numel(conc)
                        for z = zlist
                            cases(end+1) = make_case(pDir,pId,variant,soil,conc{e},conc{c},z);
                        end
                    end
                end
            else
                for c = 1:numel(conc)
                    for z = zlist
                        cases(end+1) = make_case(pDir,pId,variant,soil,'',conc{c},z);
                    end
                end
            end
        end
    end
end

function c = empty_cases()
    c = struct('pDir',{},'pId',{},'variant',{},'soil',{},'ext',{},'pit',{},'ground',{});
end

function c = make_case(pDir,pId,variant,soil,ext,pit,ground)
    c = struct('pDir',pDir,'pId',pId,'variant',variant,'soil',soil, ...
               'ext',ext,'pit',pit,'ground',ground);
end

function label = case_label(c)
    if strcmpi(c.soil,'C1')
        label = sprintf('%s/%s/ext-%s/pit-%s/z%04d', ...
            c.pDir, c.soil, c.ext, c.pit, round(c.ground*1000));
    else
        label = sprintf('%s/%s/pit-%s/z%04d', ...
            c.pDir, c.soil, c.pit, round(c.ground*1000));
    end
end

% ---------------------------------------------------------------- progress

function draw_progress(done, total, current, startTime, logfid)
    pct = 100*done/max(total,1);
    n = 30;
    filled = min(n, floor(pct/100*n));
    bar = [repmat('#',1,filled) repmat('.',1,n-filled)];
    elapsed = etime(clock, startTime);
    if done > 0
        eta = elapsed/done*(total-done);
        etaTxt = fmt_eta(eta);
    else
        etaTxt = 'estimating';
    end
    fprintf('\r[%s] %4d/%4d %5.1f%% | %-42s | %s | ETA %s', ...
        bar, done, total, pct, current, fmt_eta(elapsed), etaTxt);
    fflush(stdout);
end

function s = fmt_eta(sec)
    sec = max(0, round(sec));
    h = floor(sec/3600); m = floor(mod(sec,3600)/60); s0 = mod(sec,60);
    s = sprintf('%02d:%02d:%02d', h, m, s0);
end

% ---------------------------------------------------------------- logging

function log_event(fid, msg)
    fprintf(fid, '%s %s\n', datestr(now,'yyyy-mm-dd HH:MM:SS'), msg);
    fflush(fid);
end

function ok = build_one(c, outDir, logfid)
    try
        ok = build_433_pit_catalog_mesh(c.pId, c.variant, c.soil, ...
            c.ext, c.pit, c.ground, outDir);
    catch err
        ok = false;
        log_event(logfid, sprintf('BUILD_EXCEPTION %s: %s', case_label(c), err.message));
    end
end

function write_manifest_row(fid, c, outDir, ok)
    stem = dir_stem(c);
    mesh = fullfile(outDir, 'meshes', [stem '.msh']);
    d = dir(mesh);
    if isempty(d), mb = 0; else, mb = d.bytes/1e6; end
    fprintf(fid, '%s,%s,%s,%s,%s,%d,%d,%.3f,%.1f,%s,\n', ...
        c.pId, c.variant, c.soil, c.ext, c.pit, round(c.ground*1000), ...
        round((c.ground+0.020)*1000), 0, mb, ternary(ok,'PASS','FAIL'));
end

function stem = dir_stem(c)
    if strcmpi(c.soil,'C1')
        stem = sprintf('%s_c1_ext-%s_pit-%s_a1-433_z%04d_tierC', ...
            lower(c.pId), lower(c.ext), lower(c.pit), round(c.ground*1000));
    else
        stem = sprintf('%s_%s_pit-%s_a1-433_z%04d_tierC', ...
            lower(c.pId), lower(c.soil), lower(c.pit), round(c.ground*1000));
    end
end

function s = ternary(ok, a, b)
    if ok, s = a; else, s = b; end
end
