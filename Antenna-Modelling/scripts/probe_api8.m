% probe_api8.m
% Eighth probe: the documented example, then a negative feed offset at 865.

function probe_api8()

    fprintf('\n--- documented example (1.75 GHz) ---\n');
    p = patchMicrostrip('Length', 75e-3, 'Width', 37.5e-3, ...
        'GroundPlaneLength', 120e-3, 'GroundPlaneWidth', 120e-3, ...
        'FeedOffset', [-18.75e-3 0]);
    z = impedance(p, 1.75e9);
    s = sparameters(p, 1.75e9);
    fprintf('Zin=%6.1f %+7.1fj  S11=%.2f dB\n', real(z), imag(z), ...
        20 * log10(abs(s.Parameters(1, 1, 1))));

    fprintf('\n--- 865 MHz, W=99, L=82, negative feed ---\n');
    d = dielectric('FR4');
    d.Thickness = 1.6e-3;
    q = patchMicrostrip;
    q.Substrate = d;
    q.Height = 1.6e-3;
    q.GroundPlaneLength = 0.25;
    q.GroundPlaneWidth = 0.20;
    q.Length = 0.082;
    q.Width = 0.099;
    for fo = [-38 -30 -20]
        q2 = q;
        q2.FeedOffset = [fo * 1e-3 0];
        z = impedance(q2, 865e6);
        fprintf('  feed=%+4.0f mm: Z=%6.1f %+7.1fj\n', fo, real(z), imag(z));
    end

    fprintf('\n--- 865 MHz, W=99, L=78, negative feed ---\n');
    q3 = q;
    q3.Length = 0.078;
    for fo = [-34 -28 -20]
        q4 = q3;
        q4.FeedOffset = [fo * 1e-3 0];
        z = impedance(q4, 865e6);
        fprintf('  L=78 feed=%+4.0f mm: Z=%6.1f %+7.1fj\n', fo, real(z), imag(z));
    end
end
