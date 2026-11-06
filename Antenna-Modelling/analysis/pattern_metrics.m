% pattern_metrics.m
% Gain, efficiency and principal-plane cuts at the design frequency.
%
% pattern(obj,f) returns the full sphere as [pat, az, el] with rows indexed by
% elevation and columns by azimuth. The earlier explicit-grid form produced a
% transposed result, so the sphere form is used and indexed deliberately.

function out = pattern_metrics(ant, cfg)

    if nargin < 2
        cfg = project_config();
    end

    f0 = cfg.f0;
    [pat, az, el] = pattern(ant, f0);

    [~, ia0] = min(abs(az - 0));
    [~, ia90] = min(abs(az - 90));

    out.az = az;
    out.el = el;
    out.pattern_2d = pat;
    out.cut_phi0 = pat(:, ia0).';
    out.cut_phi90 = pat(:, ia90).';

    % Global peak and its direction
    [pk, idx] = max(pat(:));
    [iel, iaz] = ind2sub(size(pat), idx);
    out.peak_gain_dbi = pk;
    out.peak_el_deg = el(iel);
    out.peak_az_deg = az(iaz);

    % Half-power beamwidth in the elevation cut that contains the peak
    p = pat(:, iaz).';
    half = pk - 3;
    lo = iel;
    while lo > 1 && p(lo - 1) >= half
        lo = lo - 1;
    end
    hi = iel;
    while hi < numel(p) && p(hi + 1) >= half
        hi = hi + 1;
    end
    out.hpbw_deg = el(hi) - el(lo);

    out.eff = efficiency(ant, f0);
    out.frequencies = f0;
end
