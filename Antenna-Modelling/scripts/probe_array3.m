% probe_array3.m
% Full-sphere pattern; explicit az/el vectors return a transposed grid.

function probe_array3()

    cfg = project_config();
    f0 = cfg.f0;
    lambda = 299792458 / f0;

    S = load(fullfile(cfg.paths.designs, 'A1-real-tuned.mat'));
    el = S.ant;

    arr = linearArray('Element', el, 'NumElements', 2, ...
        'ElementSpacing', lambda / 2);

    cases = {[0 0], [0 90], [0 120], [0 150]};
    for k = 1:numel(cases)
        arr.PhaseShift = cases{k};
        t0 = tic;
        [pat, azG, elG] = pattern(arr, f0);
        [gmax, idx] = max(pat(:));
        [ia, ie] = ind2sub(size(pat), idx);
        fprintf('PhaseShift [%3.0f %3.0f]: %6.2f dBi at az %+6.1f  el %+6.1f  (%.0f s)\n', ...
            cases{k}(1), cases{k}(2), gmax, azG(ia), elG(ie), toc(t0));
    end
end
