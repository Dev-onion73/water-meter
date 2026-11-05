% export_stl.m
% One ASCII STL per component into results/stl/<case>/.
%
% Components keep their separate identities so a downstream solver receives
% concrete, steel, pavers, soil and the air cavity as distinct bodies rather
% than one merged solid.

function outDir = export_stl(scene, cfg, verbose)

    if nargin < 2 || isempty(cfg)
        cfg = project_config();
    end
    if nargin < 3
        verbose = true;
    end

    outDir = fullfile(cfg.paths.stl, case_name(scene));

    % Clear stale exports: component naming can change between model revisions,
    % and a leftover file would silently misrepresent the case.
    if exist(outDir, 'dir')
        stale = dir(fullfile(outDir, '*.stl'));
        for k = 1:numel(stale)
            delete(fullfile(outDir, stale(k).name));
        end
    else
        mkdir(outDir);
    end

    n = 0;

    for k = 1:numel(scene.components)
        c = scene.components(k);

        if strcmp(c.role, 'void')
            continue;
        end

        write_ascii_stl(fullfile(outDir, [sanitize(c.id) '.stl']), ...
            c.vertices, c.faces, c.id);
        n = n + 1;
    end

    if verbose
        fprintf('  STL: %d component files in %s\n', n, outDir);
    end
end

function write_ascii_stl(path, V, F, name)

    fid = fopen(path, 'w');
    fprintf(fid, 'solid %s\n', name);

    for k = 1:size(F, 1)
        a = V(F(k, 1), :);
        b = V(F(k, 2), :);
        c = V(F(k, 3), :);

        nrm = cross(b - a, c - a);
        len = norm(nrm);
        if len > 0
            nrm = nrm / len;
        else
            nrm = [0 0 0];
        end

        fprintf(fid, ' facet normal %.6e %.6e %.6e\n', nrm);
        fprintf(fid, '  outer loop\n');
        fprintf(fid, '   vertex %.6e %.6e %.6e\n', a);
        fprintf(fid, '   vertex %.6e %.6e %.6e\n', b);
        fprintf(fid, '   vertex %.6e %.6e %.6e\n', c);
        fprintf(fid, '  endloop\n');
        fprintf(fid, ' endfacet\n');
    end

    fprintf(fid, 'endsolid %s\n', name);
    fclose(fid);
end

function s = sanitize(id)

    s = regexprep(id, '[^A-Za-z0-9]+', '-');
    s = regexprep(s, '^-+|-+$', '');
end
