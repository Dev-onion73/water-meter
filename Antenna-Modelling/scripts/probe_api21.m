% probe_api21.m
% Twenty-first probe: which axis is the resonant one for FeedOffset?

function probe_api21()

    d = dielectric('FR4');
    d.Thickness = 1.6e-3;

    p = patchMicrostrip;
    p.Substrate = d;
    p.Height = 1.6e-3;
    p.GroundPlaneLength = 0.30;
    p.GroundPlaneWidth = 0.24;
    p.Length = 0.082;
    p.Width = 0.100;

    feeds = {
        [30e-3 0], [-30e-3 0], [0 30e-3], [0 -30e-3], [0 0]
    };

    for k = 1:numel(feeds)
        q = p;
        q.FeedOffset = feeds{k};
        z = impedance(q, 865e6);
        fprintf('feed=[%+5.0f %+5.0f] mm: Z=%7.1f %+8.1fj\n', ...
            feeds{k}(1) * 1e3, feeds{k}(2) * 1e3, real(z), imag(z));
    end
end
