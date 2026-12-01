function build_metal_subset(band, root)
% Build the metal-lid twin of the curated case list for one band.
%
%   build_metal_subset('433', '/path/to/Metal-Lid-433')
%   build_metal_subset('865', '/path/to/Metal-Lid-865')
%
% Skips the R2-01 open-aperture control (it has no lid). Writes
% MESH_BUILD_DONE and MESH_BUILD_SUMMARY.txt when finished.

    casesFile = fullfile(root, 'res-subset', 'cases.txt');
    txt = fileread(casesFile);
    lines = regexp(txt, '\r?\n', 'split');

    ok = 0;
    fail = 0;

    for i = 1:numel(lines)
        ln = strtrim(lines{i});
        if isempty(ln) || ln(1) == '#'
            continue;
        end
        parts = strsplit(ln, '|');
        if numel(parts) < 2
            continue;
        end
        rel = parts{1};
        stem = parts{2};
        if strncmpi(rel, 'R2-01/', 6)
            continue;
        end

        seg = strsplit(rel, '/');
        pitDir = seg{1};
        soil = seg{2};
        if strcmpi(soil, 'C1')
            ext = seg{3};
            pitC = seg{4};
        else
            ext = '';
            pitC = seg{3};
        end

        switch pitDir
            case 'R1',    pitId = 'R1'; variant = '';
            case 'R2-04', pitId = 'R2'; variant = 'R2-04';
            case 'A1',    pitId = 'A1'; variant = '';
            case 'I1',    pitId = 'I1'; variant = '';
            otherwise
                fprintf('SKIP unknown pit %s\n', pitDir);
                fail = fail + 1;
                continue;
        end

        tok = regexp(stem, '_z(\d{4})_metal_tierC$', 'tokens', 'once');
        if isempty(tok)
            fprintf('SKIP no ground %s\n', stem);
            fail = fail + 1;
            continue;
        end
        ground = str2double(tok{1}) / 1000;
        outDir = fullfile(root, 'coarse', rel);

        fprintf('BUILD %s %s z%.3f\n', rel, stem, ground);
        try
            if strcmp(band, '433')
                okOne = build_433_pit_catalog_mesh(pitId, variant, soil, ext, ...
                                                   pitC, ground, outDir, [], true);
            else
                okOne = build_865_pit_catalog_mesh(pitId, variant, soil, ext, ...
                                                   pitC, ground, outDir, [], true);
            end
            if okOne
                ok = ok + 1;
            else
                fail = fail + 1;
                fprintf('FAIL_AUDIT %s\n', stem);
            end
        catch err
            fail = fail + 1;
            fprintf('FAIL %s: %s\n', stem, err.message);
        end
    end

    fprintf('DONE ok=%d fail=%d\n', ok, fail);
    fid = fopen(fullfile(root, 'MESH_BUILD_SUMMARY.txt'), 'w');
    fprintf(fid, 'ok=%d fail=%d\n', ok, fail);
    fclose(fid);
    fid = fopen(fullfile(root, 'MESH_BUILD_DONE'), 'w');
    fprintf(fid, 'done\n');
    fclose(fid);
end
