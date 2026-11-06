% probe_a0_load.m
% Add the base loading coil a rubber-duck whip uses, to reach VSWR < 1.5.

function probe_a0_load()

    f0 = 865e6;
    c0 = 299792458;

    m = monopole;
    m.Height = 0.210;
    m.Width = 2e-3;
    m.GroundPlaneLength = 0.12;
    m.GroundPlaneWidth = 0.12;

    z0 = impedance(m, f0);
    fprintf('unloaded: Z=%6.1f %+8.1fj\n', real(z0), imag(z0));

    % Series inductance that cancels the capacitive reactance at f0
    L = -imag(z0) / (2 * pi * f0);
    fprintf('required series L = %.2f nH\n', L * 1e9);

    try
        le = lumpedElement('Impedance', 1i * -imag(z0), 'Frequency', f0);
        fprintf('lumpedElement properties: %s\n', strjoin(properties(le), ', '));
        m.Load = le;
        z1 = impedance(m, f0);
        s = sparameters(m, f0);
        g = 20 * log10(abs(s.Parameters(1, 1, 1)));
        vswr = (1 + abs(s.Parameters(1, 1, 1))) / (1 - abs(s.Parameters(1, 1, 1)));
        gain = peakRadiation(m, f0);
        fprintf('loaded:   Z=%6.1f %+8.1fj  S11=%6.2f dB  VSWR=%.2f  gain=%.2f dBi\n', ...
            real(z1), imag(z1), g, vswr, gain);
    catch err
        fprintf('lumpedElement failed: %s\n', err.message);
    end

    % Is there an inductance form?
    try
        le2 = lumpedElement('Inductance', L);
        fprintf('Inductance form accepted\n');
    catch err
        fprintf('Inductance form: %s\n', err.message);
    end
end
