% sweep_s11.m
% Return-loss sweep and the -10 dB bandwidth around the design frequency.

function out = sweep_s11(ant, cfg)

    if nargin < 2
        cfg = project_config();
    end

    f = cfg.sweep;
    s = sparameters(ant, f);
    gamma = abs(squeeze(s.Parameters(1, 1, :)));
    s11 = 20 * log10(gamma);
    vswr = (1 + gamma) ./ (1 - gamma);

    out.frequencies = f(:);
    out.s11_db = s11(:);
    out.vswr = vswr(:);

    % Bandwidth: contiguous -10 dB region containing the best match.
    [~, imin] = min(out.s11_db);
    below = out.s11_db <= cfg.accept.s11_db;

    lo = imin;
    while lo > 1 && below(lo - 1)
        lo = lo - 1;
    end
    hi = imin;
    while hi < numel(below) && below(hi + 1)
        hi = hi + 1;
    end

    if below(imin)
        out.band_lo_hz = out.frequencies(lo);
        out.band_hi_hz = out.frequencies(hi);
        out.bandwidth_hz = out.band_hi_hz - out.band_lo_hz;
    else
        out.band_lo_hz = NaN;
        out.band_hi_hz = NaN;
        out.bandwidth_hz = 0;
    end

    out.min_s11_db = min(out.s11_db);
    out.min_s11_hz = out.frequencies(imin);
    out.s11_at = @(fq) interp1(out.frequencies, out.s11_db, fq, 'linear');
end
