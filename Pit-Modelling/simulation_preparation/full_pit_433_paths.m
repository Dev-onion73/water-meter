% full_pit_433_paths.m
% Path and stem helpers for Full-Pit-Run-433.
%
%   [stem, caseDir] = full_pit_433_paths(c, root)
%
% root is the tree base (meshes or a coarse mesh tree). caseDir mirrors the
% pit/soil/concrete directory shape, so callers never rebuild the layout.

function [stem, caseDir] = full_pit_433_paths(c, root)

    if strcmpi(c.soil, 'C1')
        caseDir = fullfile(root, c.pDir, c.soil, c.ext, c.pit);
        stem = sprintf('%s_c1_ext-%s_pit-%s_a1-433_z%04d_tierC', ...
            lower(c.pId), lower(c.ext), lower(c.pit), round(c.ground*1000));
    else
        caseDir = fullfile(root, c.pDir, c.soil, c.pit);
        stem = sprintf('%s_%s_pit-%s_a1-433_z%04d_tierC', ...
            lower(c.pId), lower(c.soil), lower(c.pit), round(c.ground*1000));
    end
end
