% probe_api14.m
% Fourteenth probe: known-reference radiators at 865 MHz.

function probe_api14()

    c0 = 299792458;
    lam = c0 / 865e6;

    fprintf('lambda at 865 MHz = %.1f mm\n\n', lam * 1e3);

    fprintf('half-wave dipole:\n');
    d = dipole;
    d.Length = 0.48 * lam;
    d.Width = 2e-3;
    t = tic;
    z = impedance(d, 865e6);
    fprintf('  Z=%7.1f %+7.1fj (%.1f s)\n', real(z), imag(z), toc(t));

    fprintf('\nquarter-wave monopole over ground:\n');
    m = monopole;
    m.Height = lam / 4;
    m.Width = 3e-3;
    m.GroundPlaneLength = 0.2;
    m.GroundPlaneWidth = 0.2;
    t = tic;
    z = impedance(m, 865e6);
    fprintf('  Z=%7.1f %+7.1fj (%.1f s)\n', real(z), imag(z), toc(t));
end
