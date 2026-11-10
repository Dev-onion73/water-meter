% soil_database.m
% Three interchangeable soil scenarios surrounding the pit.
%
% These are generic dry / intermediate / wet scenarios from the earlier
% project assumptions, not measured samples from any test site. The surrounding
% domain is one of the conditions the penetration study varies, so the
% numbers must stay replaceable without touching geometry code.
%
%   db = soil_database()            % C1 surround uses standard concrete
%   db = soil_database('wet')       % C1 surround uses wet concrete

function db = soil_database(concreteCase)

    if nargin < 1 || isempty(concreteCase)
        concreteCase = 'std';
    end

    db = struct('key', {}, 'name', {}, 'em', {}, 'provenance', {}, 'scenario', {});

    db(end+1) = make('S1', 'Dry soil', 3.0, 0.00015, ...
        'Generic dry-soil scenario, not a measured sample.');

    db(end+1) = make('S2', 'Intermediate-moisture soil', 15.0, 0.035, ...
        'Generic intermediate-moisture scenario, not a measured sample.');

    db(end+1) = make('S3', 'Wet soil', 30.0, 0.15, ...
        'Generic wet-soil scenario, not a measured sample.');

    % Concrete surround: the whole domain around the pit is concrete rather
    % than soil, for example a pit cast into a larger concrete mass. The EM
    % values follow the same moisture scenario as the pit concrete, but the
    % medium keeps its own identity so the structural concrete volume checks
    % stay separate.
    cdb = concrete_database();
    switch lower(char(concreteCase))
        case {'dry', 'c-d'}, idx = 1;
        case {'std', 'c-n'}, idx = 2;
        case {'wet', 'c-w'}, idx = 3;
        otherwise
            error('soil_database:case', 'Unknown concrete case "%s".', ...
                concreteCase);
    end
    c = cdb(idx);

    db(end+1) = make('C1', 'Concrete surround', ...
        c.em.epsilon_r, c.em.conductivity, ...
        ['Entire surrounding domain modelled as concrete, not soil; ' ...
         'moisture scenario "' c.key '" (' c.name ').']);
end

function s = make(key, name, epsr, sigma, notes)

    s.key        = key;
    s.scenario   = name;
    s.name       = name;

    s.em.epsilon_r    = epsr;
    s.em.conductivity = sigma;
    s.em.relative_mu  = 1.0;
    s.em.frequency    = 865e6;

    s.provenance.source     = 'assumption';
    s.provenance.confidence = 'low';
    s.provenance.notes      = [notes ' Conductivity and permittivity are ' ...
        'frequency dependent in reality; single-frequency values used.'];
end
