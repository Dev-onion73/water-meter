% probe_array.m
% Two-element array: find which plane the phase actually steers in.

function probe_array()

    cfg = project_config();
    f0 = cfg.f0;
    lambda = 299792458 / f0;

    S = load(fullfile(cfg.paths.designs, 'A1-real-tuned.mat'));
    el = S.ant;

    arr = linearArray('Element', el, 'NumElements', 2, ...
        'ElementSpacing', lambda / 2);

    for phase = [0 45 90 120]
        arr.PhaseShift = phase;
        for azCut = [0 90]
            [pat, az, elv] = pattern(arr, f0, azCut, -90:0.5:90);
            [gmax, im] = max(pat(:));
            fprintf('phase %3.0f  az %2.0f : max %6.2f dBi at el %+5.1f deg\n', ...
                phase, azCut, gmax, elv(im));
        end
    end
end
