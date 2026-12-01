function build_i1_only_433()
% Rebuild ONLY the 288 I1 cases, with live progress, ETA and detailed log.
% Audit failures are logged and skipped. Shutdown only if zero failures.
%
% Manifest is written to MANIFEST-I1.csv; the caller merges it into MANIFEST.csv.

    root = '/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Full-Pit-Run-433';
    manifest = fullfile(root, 'MANIFEST-I1.csv');
    logPath  = fullfile(root, 'i1-build-detailed.log');
    autoShutdown = strcmp(getenv('FULL_PIT_AUTO_SHUTDOWN'), '1');

    cases = make_cases();
    total = numel(cases);

    fid = fopen(manifest, 'w');
    logfid = fopen(logPath, 'w');
    fprintf(fid, 'pit,variant,soil,external_concrete,pit_concrete,ground_mm,patch_mm,cells,mesh_mb,audit,notes\n');
    log_event(logfid, sprintf('I1 START total=%d auto_shutdown=%d', total, autoShutdown));

    startTime = clock;
    failed = 0;

    for i = 1:total
        c = cases(i);
        label = case_label(c);
        draw_progress(i-1, total, label, startTime);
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

        mesh = fullfile(outDir, 'meshes', [dir_stem(c) '.msh']);
        d = dir(mesh);
        if isempty(d), mb = 0; else, mb = d.bytes/1e6; end
        if ok
            log_event(logfid, sprintf('CASE_OK %d/%d %s mesh=%.1fMB case_s=%.1f elapsed_s=%.1f', ...
                i, total, label, mb, dt, etime(clock, startTime)));
        else
            failed = failed + 1;
            log_event(logfid, sprintf('CASE_FAIL %d/%d %s mesh=%.1fMB; skipped', ...
                i, total, label, mb));
            fprintf('\nSKIP audit-failed: %s\n', label);
        end
        write_row(fid, c, outDir, ok);
    end

    draw_progress(total, total, sprintf('COMPLETE %d passed / %d failed', total-failed, failed), ...
        startTime);
    fprintf('\n');
    log_event(logfid, sprintf('I1 COMPLETE passed=%d failed=%d elapsed_s=%.1f', ...
        total-failed, failed, etime(clock, startTime)));
    fclose(fid);

    if autoShutdown && failed == 0
        log_event(logfid, 'AUTO_SHUTDOWN: all I1 cases passed');
        fclose(logfid);
        system('sync');
        system('shutdown -h now');
    else
        log_event(logfid, 'DONE: no shutdown');
        fclose(logfid);
    end
end

% ---------------------------------------------------------------- cases

function c = make_cases()
    c = struct('pDir',{},'pId',{},'variant',{},'soil',{},'ext',{},'pit',{},'ground',{});
    soils = {'S1','S2','S3','C1'};
    conc  = {'C-D','C-N','C-W'};
    zlist = 0:0.100:1.480;
    if abs(zlist(end)-1.480) > 1e-9, zlist(end+1) = 1.480; end
    for b = 1:numel(soils)
        soil = soils{b};
        if strcmpi(soil,'C1')
            for e = 1:numel(conc)
                for k = 1:numel(conc)
                    for z = zlist
                        c(end+1) = mk('I1','I1','',soil,conc{e},conc{k},z);
                    end
                end
            end
        else
            for k = 1:numel(conc)
                for z = zlist
                    c(end+1) = mk('I1','I1','',soil,'',conc{k},z);
                end
            end
        end
    end
end

function c = mk(pDir,pId,variant,soil,ext,pit,z)
    c = struct('pDir',pDir,'pId',pId,'variant',variant,'soil',soil, ...
               'ext',ext,'pit',pit,'ground',z);
end

function label = case_label(c)
    if strcmpi(c.soil,'C1')
        label = sprintf('I1/%s/ext-%s/pit-%s/z%04d', c.soil, c.ext, c.pit, round(c.ground*1000));
    else
        label = sprintf('I1/%s/pit-%s/z%04d', c.soil, c.pit, round(c.ground*1000));
    end
end

% ---------------------------------------------------------------- progress

function draw_progress(done, total, current, startTime)
    pct = 100*done/max(total,1);
    n = 30; filled = min(n, floor(pct/100*n));
    bar = [repmat('#',1,filled) repmat('.',1,n-filled)];
    elapsed = etime(clock, startTime);
    if done > 0
        etaTxt = fmt_eta(elapsed/done*(total-done));
    else
        etaTxt = 'estimating';
    end
    fprintf('\r[%s] %3d/%3d %5.1f%% | %-34s | %s | ETA %s', ...
        bar, done, total, pct, current, fmt_eta(elapsed), etaTxt);
    fflush(stdout);
end

function s = fmt_eta(sec)
    sec = max(0, round(sec));
    s = sprintf('%02d:%02d:%02d', floor(sec/3600), floor(mod(sec,3600)/60), mod(sec,60));
end

% ---------------------------------------------------------------- io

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

function write_row(fid, c, outDir, ok)
    stem = dir_stem(c);
    d = dir(fullfile(outDir,'meshes',[stem '.msh']));
    if isempty(d), mb = 0; else, mb = d.bytes/1e6; end
    status = 'FAIL'; if ok, status = 'PASS'; end
    fprintf(fid, '%s,%s,%s,%s,%s,%d,%d,%.3f,%.1f,%s,\n', ...
        c.pId, c.variant, c.soil, c.ext, c.pit, round(c.ground*1000), ...
        round((c.ground+0.020)*1000), 0, mb, status);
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
