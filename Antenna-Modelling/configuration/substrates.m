% substrates.m
% Dielectric objects for the two cases every printed candidate is built on.

function s = substrates(kind, cfg)

    if nargin < 2
        cfg = project_config();
    end
    if nargin < 1
        kind = 'fr4';
    end

    switch lower(kind)
        case 'fr4'
            spec = cfg.substrate.fr4;
        case 'fr4_32'
            spec = cfg.substrate.fr4_32;
        case 'ideal'
            spec = cfg.substrate.ideal;
        case 'air'
            spec = cfg.substrate.air;
        case 'foam'
            spec = cfg.substrate.foam;
        case 'ptfe'
            spec = cfg.substrate.ptfe;
        case 'stands'
            spec = cfg.substrate.stands;
        case 'carrier'
            spec = cfg.substrate.carrier;
        otherwise
            error('substrates:kind', 'Unknown substrate "%s".', kind);
    end

    s = dielectric('FR4');           % start from the catalog entry
    s.Name = sprintf('%s_%s', upper(kind), 'custom');
    s.EpsilonR = spec.epsilon_r;
    s.LossTangent = spec.loss_tangent;
    s.Thickness = spec.thickness;
end
