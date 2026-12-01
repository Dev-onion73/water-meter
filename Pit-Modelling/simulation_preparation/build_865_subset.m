function build_865_subset(root)
% Build the 865 MHz twin of the curated res-subset case list.
%
%   build_865_subset('/path/to/Test-Runs/Full-Pit-Run-865')
%
% Reads <root>/res-subset/cases.txt (rel|stem|group), rebuilds each 865 mesh
% under <root>/coarse/<rel>/meshes, and writes MESH_BUILD_DONE when finished.

    if nargin < 1 || isempty(root)
        root = '/run/media/Monke/SN_data/Projects/water-meter/Test-Runs/Full-Pit-Run-865';
    end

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
            case 'R2-01', pitId = 'R2'; variant = 'R2-01';
            case 'R2-04', pitId = 'R2'; variant = 'R2-04';
            case 'A1',    pitId = 'A1'; variant = '';
            case 'I1',    pitId = 'I1'; variant = '';
            otherwise
                fprintf('SKIP unknown pit %s\n', pitDir);
                fail = fail + 1;
                continue;
        end

        tok = regexp(stem, '_z(\d{4})_tierC$', 'tokens', 'once');
        if isempty(tok)
            fprintf('SKIP no ground %s\n', stem);
            fail = fail + 1;
            continue;
        end
        ground = str2double(tok{1}) / 1000;
        outDir = fullfile(root, 'coarse', rel);

        fprintf('BUILD %s %s z%.3f\n', rel, stem, ground);
        try
            okOne = build_865_pit_catalog_mesh(pitId, variant, soil, ext, ...
                                               pitC, ground, outDir);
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
