% probe_array4.m
% Boresight gain for 2- and 4-element arrays (coupling included).

function probe_array4()

    cfg = project_config();
    f0 = cfg.f0;
    lambda = 299792458 / f0;

    S = load(fullfile(cfg.paths.designs, 'A1-real-tuned.mat'));
    el = S.ant;

    fprintf('single element: %.2f dBi\n', peakRadiation(el, f0));

    for n = [2 4]
        arr = linearArray('Element', el, 'NumElements', n, ...
            'ElementSpacing', lambda / 2);
        arr.PhaseShift = zeros(1, n);
        g = peakRadiation(arr, f0);
        fprintf('%d elements at 0.5 lambda: %.2f dBi  (ideal %.2f, coupling %.2f dB)\n', ...
            n, g, peakRadiation(el, f0) + 10 * log10(n), ...
            g - (peakRadiation(el, f0) + 10 * log10(n)));
    end
end
