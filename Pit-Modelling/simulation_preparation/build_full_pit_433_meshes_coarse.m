function build_full_pit_433_meshes_coarse(resume)
% Coarse Tier C rebuild for the Full-Pit-Run-433 solve campaign.
%
%   build_full_pit_433_meshes_coarse()        % or (false) / (true) to resume
%
% Writes into Test-Runs/Full-Pit-Run-433/coarse/, mirroring the pit/soil/
% concrete tree of the original meshes. The originals are root-owned and are
% NOT touched: they stay as provenance, and this run needs no sudo.
%
% Why a separate tree: the original meshes are 0.87-1.45 M cells, projecting
% 22-36 GB of Palace peak memory against 26 GB available. pit_433_resolution
% brings every case under an 18 GB budget.
%
% Resumable: a case whose mesh already exists and whose audit says PASS is
% skipped. There is no shutdown path anywhere in this driver.

    if nargin < 1 || isempty(resume), resume = true; end

    root = '/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Full-Pit-Run-433/coarse';
    if ~exist(root, 'dir'), mkdir(root); end

    manifest = fullfile(root, 'MANIFEST-coarse.csv');
    logPath = fullfile(root, 'full-build-coarse-detailed.log');
    cases = full_pit_433_cases(false);
    total = numel(cases);

    logfid = fopen(logPath, 'a');
    log_event(logfid, sprintf('START total=%d resume=%d resolution=R1/R2/A1 40mm I1 70mm', ...
        total, resume));

    startTime = clock;
    built = 0; skipped = 0; failed = 0;

    for i = 1:total
        c = cases(i);
        label = case_label(c);
        [stem, caseDir] = full_pit_433_paths(c, root);
        meshPath = fullfile(caseDir, 'meshes', [stem '.msh']);
        auditPath = fullfile(caseDir, 'audits', [stem '.audit.txt']);

        if resume && exist(meshPath, 'file') && audit_passed(auditPath)
            skipped = skipped + 1;
            continue;
        end

        draw_progress(built + skipped + failed, total, label, startTime, logfid);

        if ~exist(caseDir, 'dir'), mkdir(caseDir); end

        t0 = tic;
        ok = false;
        try
            ok = build_433_pit_catalog_mesh(c.pId, c.variant, c.soil, ...
                c.ext, c.pit, c.ground, caseDir);
        catch err
            log_event(logfid, sprintf('BUILD_EXCEPTION %s: %s', label, err.message));
        end
        dt = toc(t0);

        if ok
            built = built + 1;
        else
            failed = failed + 1;
            log_event(logfid, sprintf('CASE_FAIL %d/%d %s case_s=%.1f', ...
                i, total, label, dt));
        end

        cells = mesh_cells(meshPath);
        mb = mesh_mb(meshPath);
        if ok
            log_event(logfid, sprintf('CASE_OK %d/%d %s cells=%d (%.3fM) mesh=%.1fMB case_s=%.1f', ...
                i, total, label, cells, cells/1e6, mb, dt));
        end
        write_manifest_row(manifest, c, cells, mb, ok);
    end

    fprintf('\n');
    log_event(logfid, sprintf('COMPLETE built=%d skipped=%d failed=%d', ...
        built, skipped, failed));
    fprintf('COMPLETE built=%d skipped=%d failed=%d\n', built, skipped, failed);
    fclose(logfid);
end

% ---------------------------------------------------------------- helpers

function tf = audit_passed(auditPath)
    tf = false;
    if ~exist(auditPath, 'file'), return; end
    txt = fileread(auditPath);
    tf = ~isempty(strfind(txt, 'AUDIT: PASS'));
end

function n = mesh_cells(meshPath)
% Parse $Nodes count from the Gmsh header. Cheap and exact.
    n = 0;
    if ~exist(meshPath, 'file'), return; end
    fid = fopen(meshPath, 'r');
    fgetl(fid); fgetl(fid); fgetl(fid); fgetl(fid);
    fgetl(fid);            % physical name count
    while true
        ln = fgetl(fid);
        if ~ischar(ln), break; end
        if strncmp(ln, '$EndPhysicalNames', 17), break; end
    end
    fgetl(fid);            % $Nodes
    n = str2double(fgetl(fid));
    fclose(fid);
end

function mb = mesh_mb(meshPath)
    d = dir(meshPath);
    if isempty(d), mb = 0; else, mb = d.bytes/1e6; end
end

function write_manifest_row(manifest, c, cells, mb, ok)
    newFile = ~exist(manifest, 'file');
    fid = fopen(manifest, 'a');
    if newFile
        fprintf(fid, 'pit,variant,soil,external_concrete,pit_concrete,ground_mm,patch_mm,cells,mesh_mb,audit,notes\n');
    end
    fprintf(fid, '%s,%s,%s,%s,%s,%d,%d,%d,%.1f,%s,\n', ...
        c.pId, c.variant, c.soil, c.ext, c.pit, round(c.ground*1000), ...
        round((c.ground+0.020)*1000), cells, mb, ternary(ok,'PASS','FAIL'));
    fclose(fid);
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

function log_event(fid, msg)
    fprintf(fid, '%s %s\n', datestr(now,'yyyy-mm-dd HH:MM:SS'), msg);
    fflush(fid);
end

function s = ternary(ok, a, b)
    if ok, s = a; else, s = b; end
end
