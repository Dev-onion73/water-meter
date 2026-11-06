% probe_api15.m
% Fifteenth probe: FR4 1.6 mm at 1.75 GHz, and infinite ground at 865 MHz.

function probe_api15()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;
    scale = 1.75e9 / 865e6;

    fprintf('--- FR4 1.6 mm, standard geometry, 1.75 GHz ---\n');
    p = patchMicrostrip('Length', 75e-3, 'Width', 37.5e-3, ...
        'GroundPlaneLength', 120e-3, 'GroundPlaneWidth', 120e-3, ...
        'FeedOffset', [-18.75e-3 0]);
    p.Substrate = d;
    p.Height = 1.6e-3;
    z = impedance(p, 1.75e9);
    fprintf('  Z=%8.2f %+9.2fj\n', real(z), imag(z));

    fprintf('\n--- infinite ground, scaled geometry, 865 MHz ---\n');
    q = patchMicrostrip('Length', 75e-3 * scale, 'Width', 37.5e-3 * scale, ...
        'GroundPlaneLength', Inf, 'GroundPlaneWidth', Inf, ...
        'FeedOffset', [-18.75e-3 * scale 0]);
    q.Substrate = d;
    q.Height = 1.6e-3;
    z = impedance(q, 865e6);
    s = sparameters(q, 865e6);
    fprintf('  Z=%8.2f %+9.2fj  S11=%.2f dB\n', real(z), imag(z), ...
        20 * log10(abs(s.Parameters(1, 1, 1))));

    fprintf('\n--- mesh properties after analysis ---\n');
    m = mesh(p);
    disp(m);
end
