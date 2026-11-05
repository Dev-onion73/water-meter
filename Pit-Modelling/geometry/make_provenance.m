% make_provenance.m
% Uniform provenance record attached to every geometry component.

function p = make_provenance(source, confidence, status, notes)

    if nargin < 4
        notes = '';
    end

    p.source     = source;
    p.confidence = confidence;
    p.status     = status;
    p.notes      = notes;
end
