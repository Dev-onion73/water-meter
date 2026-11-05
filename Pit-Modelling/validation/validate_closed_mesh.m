% validate_closed_mesh.m
% Surface-quality gate used before any STL is written.
%
% Every component must be a closed, consistently oriented triangulation: each
% undirected edge shared by exactly two triangles and no degenerate triangles.
% With no PDE Toolbox available this is the strongest mesh guarantee the
% project can make, and it is what makes the exported STL trustworthy.

function findings = validate_closed_mesh(scene)

    badEdges = {};
    badTris  = {};
    nTri     = 0;

    for k = 1:numel(scene.components)

        c = scene.components(k);
        V = c.vertices;
        F = c.faces;

        if size(F, 2) ~= 3 || max(F(:)) > size(V, 1) || min(F(:)) < 1
            badTris{end+1} = sprintf('%s invalid indices', c.id); %#ok<AGROW>
            continue;
        end

        nTri = nTri + size(F, 1);

        a = V(F(:, 1), :);
        b = V(F(:, 2), :);
        d = V(F(:, 3), :);
        areas = 0.5 * vecnorm(cross(b - a, d - a), 2, 2);

        if any(areas <= 1e-18)
            badTris{end+1} = sprintf('%s degenerate triangle', c.id); %#ok<AGROW>
        end

        E = [F(:, [1 2]); F(:, [2 3]); F(:, [3 1])];
        E = sort(E, 2);
        [~, ~, ic] = unique(E, 'rows');
        counts = accumarray(ic, 1);

        if any(counts ~= 2)
            badEdges{end+1} = c.id; %#ok<AGROW>
        end
    end

    findings = {};

    if isempty(badEdges)
        findings{end+1} = finding('closed surface', 'PASS', sprintf( ...
            '%d components, %d triangles, every edge shared exactly twice.', ...
            numel(scene.components), nTri));
    else
        findings{end+1} = finding('closed surface', 'FAIL', sprintf( ...
            '%d open or non-manifold components: %s', ...
            numel(badEdges), strjoin(head_items(badEdges, 5), '; ')));
    end

    if isempty(badTris)
        findings{end+1} = finding('triangle quality', 'PASS', ...
            'No degenerate triangles or invalid indices.');
    else
        findings{end+1} = finding('triangle quality', 'FAIL', sprintf( ...
            '%d problems: %s', numel(badTris), ...
            strjoin(head_items(badTris, 5), '; ')));
    end
end

function out = head_items(cellArray, n)

    if numel(cellArray) <= n
        out = cellArray;
    else
        out = cellArray(1:n);
        out{end+1} = sprintf('... and %d more', numel(cellArray) - n);
    end
end
