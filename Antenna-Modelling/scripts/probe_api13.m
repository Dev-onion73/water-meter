% probe_api13.m
% Thirteenth probe: same objects at 865 MHz and 1.75 GHz.

function probe_api13()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;
    scale = 1.75e9 / 865e6;

    fprintf('--- standard 1.75 GHz object ---\n');
    p = patchMicrostrip('Length', 75e-3, 'Width', 37.5e-3, ...
        'GroundPlaneLength', 120e-3, 'GroundPlaneWidth', 120e-3, ...
        'FeedOffset', [-18.75e-3 0]);
    for f = [1.75e9 865e6]
        z = impedance(p, f);
        fprintf('  %.0f MHz: Z=%8.2f %+9.2fj\n', f / 1e6, real(z), imag(z));
    end

    fprintf('\n--- scaled 865 MHz object ---\n');
    q = patchMicrostrip('Length', 75e-3 * scale, 'Width', 37.5e-3 * scale, ...
        'GroundPlaneLength', 120e-3 * scale, 'GroundPlaneWidth', 120e-3 * scale, ...
        'FeedOffset', [-18.75e-3 * scale 0]);
    for f = [1.75e9 865e6 700e6 1.0e9]
        z = impedance(q, f);
        fprintf('  %.0f MHz: Z=%8.2f %+9.2fj\n', f / 1e6, real(z), imag(z));
    end
end
