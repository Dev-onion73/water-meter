% validate_intersections.m
% Overlap audit.
%
% Construction interfaces must touch, never overlap. The only permitted
% volumetric containment is an embedded component (reinforcement) inside a
% structural solid. The air cavity must never be intruded on.

function findings = validate_intersections(scene)

    tol = project_config().tol.overlap_abs;
    comps = scene.components;
    n = numel(comps);

    overlaps = {};
    uncontained = {};

    for i = 1:n-1
        a = comps(i);

        for j = i+1:n
            b = comps(j);

            lo = max(a.origin, b.origin);
            hi = min(a.origin + a.size, b.origin + b.size);

            if any((hi - lo) <= tol)
                continue;
            end

            if strcmp(a.role, 'embedded') || strcmp(b.role, 'embedded')
                if strcmp(a.role, 'embedded') && strcmp(b.role, 'embedded')
                    overlaps{end+1} = sprintf('%s / %s (embedded bars intersect)', a.id, b.id); %#ok<AGROW>
                    continue;
                end

                if strcmp(a.role, 'embedded')
                    [emb, host] = deal(a, b);
                else
                    [emb, host] = deal(b, a);
                end

                if strcmp(host.role, 'void')
                    overlaps{end+1} = sprintf('%s intrudes into %s', emb.id, host.id); %#ok<AGROW>
                end
                continue;
            end

            overlaps{end+1} = sprintf('%s / %s', a.id, b.id); %#ok<AGROW>
        end
    end

    % Every embedded component must be fully inside a structural solid.
    solidIdx = find(strcmp({comps.role}, 'solid') & ...
                    ~strcmp({comps.group}, 'soil'));

    for i = find(strcmp({comps.role}, 'embedded'))
        contained = false;
        for j = solidIdx
            if contains(comps(i), comps(j), tol)
                contained = true;
                break;
            end
        end
        if ~contained
            uncontained{end+1} = comps(i).id; %#ok<AGROW>
        end
    end

    findings = {};

    if isempty(overlaps)
        findings{end+1} = finding('component overlaps', 'PASS', ...
            sprintf('%d components checked, no unintended overlap.', n));
    else
        findings{end+1} = finding('component overlaps', 'FAIL', ...
            sprintf('%d violations: %s', numel(overlaps), ...
                    strjoin(first_items(overlaps, 5), '; ')));
    end

    if isempty(uncontained)
        findings{end+1} = finding('embedded containment', 'PASS', ...
            'Every reinforcement bar lies inside a structural solid.');
    else
        findings{end+1} = finding('embedded containment', 'FAIL', ...
            sprintf('%d bars outside any solid: %s', numel(uncontained), ...
                    strjoin(first_items(uncontained, 5), '; ')));
    end
end

function tf = contains(inner, outer, tol)

    tf = all(inner.origin >= outer.origin - tol) && ...
         all(inner.origin + inner.size <= outer.origin + outer.size + tol);
end

function out = first_items(cellArray, n)

    if numel(cellArray) <= n
        out = cellArray;
    else
        out = cellArray(1:n);
        out{end+1} = sprintf('... and %d more', numel(cellArray) - n);
    end
end
