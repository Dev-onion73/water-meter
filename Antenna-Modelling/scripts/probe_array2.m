% probe_array2.m
% PhaseShift may need a per-element vector rather than a scalar.

function probe_array2()

    cfg = project_config();
    f0 = cfg.f0;
    lambda = 299792458 / f0;

    S = load(fullfile(cfg.paths.designs, 'A1-real-tuned.mat'));
    el = S.ant;

    arr = linearArray('Element', el, 'NumElements', 2, ...
        'ElementSpacing', lambda / 2);

    disp(properties(arr)');

    cases = {[0 0], [0 90], [0 120], [0 150]};
    for k = 1:numel(cases)
        arr.PhaseShift = cases{k};
        for azCut = [0 90]
            [pat, ~, elv] = pattern(arr, f0, azCut, -90:0.5:90);
            [gmax, im] = max(pat(:));
            fprintf('PhaseShift [%3.0f %3.0f]  az %2.0f : %6.2f dBi at el %+5.1f\n', ...
                cases{k}(1), cases{k}(2), azCut, gmax, elv(im));
        end
    end
end
