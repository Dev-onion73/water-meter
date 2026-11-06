% probe_show2.m
% Does show() create a figure when called without an output argument?

function probe_show2()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    p = patchMicrostrip;
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.Length = 80e-3;
    p.Width = 50e-3;
    p.GroundPlaneLength = 220e-3;
    p.GroundPlaneWidth = 160e-3;
    p.FeedOffset = [24e-3 0];

    try
        show(p);
        fprintf('show completed\n');
    catch err
        fprintf('show error: %s\n', err.message);
    end

    figs = findall(groot, 'Type', 'figure');
    uifigs = findall(groot, 'Type', 'uifigure');
    fprintf('figures=%d uifigures=%d\n', numel(figs), numel(uifigs));

    for k = 1:numel(figs)
        fprintf('  fig %d: name="%s" visible=%s class=%s\n', k, ...
            get(figs(k), 'Name'), get(figs(k), 'Visible'), class(figs(k)));
    end
end
