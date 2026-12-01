% full_pit_433_cases.m
% Case enumeration for Full-Pit-Run-433.
%
%   cases = full_pit_433_cases()        % all 738 (41 positions x 18 cases)
%   cases = full_pit_433_cases(true)    % two pilots
%
% Single definition shared by build_full_pit_433_meshes (original Tier C) and
% build_full_pit_433_meshes_coarse, so the two can never enumerate a
% different matrix.
%
% Each case: pDir, pId, variant, soil, ext, pit, ground

function cases = full_pit_433_cases(pilotOnly)

    if nargin < 1 || isempty(pilotOnly), pilotOnly = false; end

    if pilotOnly
        cases = empty_cases();
        cases(end+1) = make_case('R1','R1','','S2','','C-N',0.200);
        cases(end+1) = make_case('R1','R1','','C1','C-D','C-W',0.200);
        return;
    end

    pits = {
        'R1',   'R1',   '',      0.480
        'R2-01','R2',   'R2-01', 0.500
        'R2-04','R2',   'R2-04', 0.500
        'A1',   'A1',   '',      0.580
        'I1',   'I1',   '',      1.480
    };
    soils = {'S1','S2','S3','C1'};
    conc  = {'C-D','C-N','C-W'};
    cases = empty_cases();
    for a = 1:size(pits,1)
        pDir = pits{a,1}; pId = pits{a,2}; variant = pits{a,3}; top = pits{a,4};
        zlist = 0:0.100:top;
        if abs(zlist(end)-top) > 1e-9, zlist(end+1) = top; end
        for b = 1:numel(soils)
            soil = soils{b};
            if strcmpi(soil,'C1')
                for e = 1:numel(conc)
                    for c = 1:numel(conc)
                        for z = zlist
                            cases(end+1) = make_case(pDir,pId,variant,soil,conc{e},conc{c},z);
                        end
                    end
                end
            else
                for c = 1:numel(conc)
                    for z = zlist
                        cases(end+1) = make_case(pDir,pId,variant,soil,'',conc{c},z);
                    end
                end
            end
        end
    end
end

function c = empty_cases()
    c = struct('pDir',{},'pId',{},'variant',{},'soil',{},'ext',{},'pit',{},'ground',{});
end

function c = make_case(pDir,pId,variant,soil,ext,pit,ground)
    c = struct('pDir',pDir,'pId',pId,'variant',variant,'soil',soil, ...
               'ext',ext,'pit',pit,'ground',ground);
end
