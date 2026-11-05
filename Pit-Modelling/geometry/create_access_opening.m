% create_access_opening.m
% Access-opening rectangle expressed in the internal cavity frame.
%
% The opening and the cover are separate parameters by project requirement: a
% cover size must not be inferred from the opening, and the roof must not be
% assumed to be open across its whole footprint.

function opening = create_access_opening(cfg)

    L = cfg.cavity.internal(1);
    W = cfg.cavity.internal(2);

    opening.x0 = cfg.roof.opening.offset(1);
    opening.y0 = cfg.roof.opening.offset(2);
    opening.w  = cfg.roof.opening.size(1);
    opening.h  = cfg.roof.opening.size(2);

    tol = 1e-12;

    if opening.w <= 0 || opening.h <= 0
        error('create_access_opening:size', 'Roof opening must have positive size.');
    end
    if opening.x0 < -tol || opening.y0 < -tol
        error('create_access_opening:position', 'Roof opening starts outside the cavity.');
    end
    if opening.x0 + opening.w > L + tol || opening.y0 + opening.h > W + tol
        error('create_access_opening:position', ...
            'Roof opening exceeds the internal cavity (%s).', cfg.id);
    end
end
