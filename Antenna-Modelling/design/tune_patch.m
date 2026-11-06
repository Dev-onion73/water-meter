% tune_patch.m
% Find patch length and feed offset that put S11 at the design frequency.
%
% The Antenna Toolbox design() call sets resonance but not matching, and on a
% thin substrate the probe position changes both R and X. A small grid search is
% used rather than a local optimiser: the impedance surface is noisy at this
% mesh density, and a gradient step can chase noise.

function [best, table] = tune_patch(base, f0, opts)

    if nargin < 3
        opts = struct();
    end
    if ~isfield(opts, 'length_offsets')
        opts.length_offsets = [-0.01 0 0.01];
    end
    if ~isfield(opts, 'feed_fractions')
        opts.feed_fractions = [0.28 0.32 0.36];
    end

    L0 = base.Length;
    W0 = base.Width;

    table = struct('length', {}, 'feed', {}, 's11_db', {}, 'R', {}, 'X', {});
    bestS11 = inf;
    bestLength = NaN;
    bestFeed = NaN;

    for dL = opts.length_offsets
        L = L0 * (1 + dL);

        for frac = opts.feed_fractions
            feed = frac * L;
            if feed >= L / 2 - 2e-3
                continue;
            end

            try
                p = base;
                p.Length = L;
                p.FeedOffset = [feed, 0];

                s = sparameters(p, f0);
                s11 = 20 * log10(abs(s.Parameters(1, 1, 1)));
                z = impedance(p, f0);

                table(end+1) = struct('length', L, 'feed', feed, ...
                    's11_db', s11, 'R', real(z), 'X', imag(z)); %#ok<AGROW>

                % Antenna objects are handles: keeping `p` would alias the
                % object that later iterations mutate, so the chosen design
                % would always be the last grid point. Store scalars instead
                % and rebuild the antenna once, after the search.
                if s11 < bestS11
                    bestS11 = s11;
                    bestLength = L;
                    bestFeed = feed;
                end
            catch err
                fprintf('    tuning skipped L=%.1f mm feed=%.1f mm: %s\n', ...
                    L * 1e3, feed * 1e3, err.message);
            end
        end
    end

    if isinf(bestS11)
        error('tune_patch:failed', 'No candidate design produced a result.');
    end

    best = base;
    best.Length = bestLength;
    best.FeedOffset = [bestFeed, 0];
end
