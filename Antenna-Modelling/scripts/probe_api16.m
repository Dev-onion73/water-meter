% probe_api16.m
% Sixteenth probe: isolate Substrate vs Height.

function probe_api16()

    mk = @() patchMicrostrip('Length', 75e-3, 'Width', 37.5e-3, ...
        'GroundPlaneLength', 120e-3, 'GroundPlaneWidth', 120e-3, ...
        'FeedOffset', [-18.75e-3 0]);

    fprintf('1) default substrate (untouched), height untouched\n');
    p = mk();
    fprintf('   substrate thickness=%.2f mm height=%.2f mm\n', ...
        p.Substrate.Thickness * 1e3, p.Height * 1e3);
    z = impedance(p, 1.75e9);
    fprintf('   Z=%8.2f %+9.2fj\n', real(z), imag(z));

    fprintf('\n2) Substrate = FR4 6 mm, Height = 6 mm\n');
    p = mk();
    s6 = dielectric('FR4');
    s6.Thickness = 6e-3;
    p.Substrate = s6;
    p.Height = 6e-3;
    z = impedance(p, 1.75e9);
    fprintf('   Z=%8.2f %+9.2fj\n', real(z), imag(z));

    fprintf('\n3) Substrate = FR4 1.6 mm, Height = 6 mm (mismatch)\n');
    p = mk();
    s16 = dielectric('FR4');
    s16.Thickness = 1.6e-3;
    p.Substrate = s16;
    p.Height = 6e-3;
    z = impedance(p, 1.75e9);
    fprintf('   Z=%8.2f %+9.2fj\n', real(z), imag(z));

    fprintf('\n4) Substrate = FR4 1.6 mm, Height = 1.6 mm (matched)\n');
    p = mk();
    p.Substrate = s16;
    p.Height = 1.6e-3;
    z = impedance(p, 1.75e9);
    fprintf('   Z=%8.2f %+9.2fj\n', real(z), imag(z));
end
