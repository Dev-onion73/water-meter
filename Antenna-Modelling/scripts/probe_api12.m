% probe_api12.m
% Twelfth probe: is the 865 MHz result mesh-limited?

function probe_api12()

    scale = 1.75e9 / 865e6;
    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    p = patchMicrostrip('Length', 75e-3 * scale, 'Width', 37.5e-3 * scale, ...
        'GroundPlaneLength', 120e-3 * scale, 'GroundPlaneWidth', 120e-3 * scale, ...
        'FeedOffset', [-18.75e-3 * scale 0]);
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.FeedWidth = 2.0e-3 * scale;

    try
        m = mesh(p);
        fprintf('auto mesh: %s\n', mat2str(size(m)));
    catch err
        fprintf('mesh query failed: %s\n', err.message);
    end

    fprintf('\nmanual mesh, max edge 10 mm:\n');
    try
        meshconfig(p, 'manual');
        mesh(p, 'MaxEdgeLength', 10e-3);
        t = tic;
        z = impedance(p, 865e6);
        fprintf('  Z=%7.1f %+8.1fj  (%.1f s)\n', real(z), imag(z), toc(t));
    catch err
        fprintf('  failed: %s\n', err.message);
    end

    fprintf('\nmanual mesh, max edge 6 mm:\n');
    try
        q = p;
        meshconfig(q, 'manual');
        mesh(q, 'MaxEdgeLength', 6e-3);
        t = tic;
        z = impedance(q, 865e6);
        fprintf('  Z=%7.1f %+8.1fj  (%.1f s)\n', real(z), imag(z), toc(t));
    catch err
        fprintf('  failed: %s\n', err.message);
    end
end
