% probe_show.m
% How does show() behave in headless mode, and can its figure be exported?

function probe_show()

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

    before = get(0, 'Children');

    try
        out = show(p);
        fprintf('show returned: %s\n', class(out));
    catch err
        fprintf('show error: %s\n', err.message);
    end

    after = get(0, 'Children');
    fprintf('figures before=%d after=%d\n', numel(before), numel(after));

    fig = gcf;
    fprintf('current figure name: %s, visible: %s\n', get(fig, 'Name'), ...
        get(fig, 'Visible'));
    fprintf('axes: %d\n', numel(findobj(fig, 'Type', 'axes')));

    path = fullfile('/tmp', 'geometry_show_test.png');
    exportgraphics(fig, path, 'Resolution', 150);
    fprintf('exported: %s (exists=%d)\n', path, exist(path, 'file') > 0);
end
