% plot_pattern_3d.m
% Three-dimensional radiation pattern reconstructed from the azimuth/elevation
% grid, radius scaled linearly from the gain in dBi.

function fig = plot_pattern_3d(metrics, label, basePath, cfg)

    if nargin < 4
        cfg = project_config();
    end

    [AZ, EL] = meshgrid(metrics.az, metrics.el);

    % Radius on a dB scale relative to the peak, so sidelobes are visible.
    R = 10 .^ ((metrics.pattern_2d - metrics.peak_gain_dbi) / 20);
    R = max(R, 1e-3);

    X = R .* cosd(EL) .* cosd(AZ);
    Y = R .* cosd(EL) .* sind(AZ);
    Z = R .* sind(EL);

    fig = figure('Name', sprintf('%s 3D pattern', label), 'Color', 'w', ...
        'Visible', 'off', 'Position', [100 100 900 700]);
    ax = axes(fig);

    surf(ax, X, Y, Z, metrics.pattern_2d, 'EdgeColor', 'none');
    axis(ax, 'equal');
    grid(ax, 'on');
    view(ax, 35, 25);
    colormap(ax, jet);
    caxis(ax, [metrics.peak_gain_dbi - 25, metrics.peak_gain_dbi]);
    cb = colorbar(ax);
    cb.Label.String = 'Gain (dBi)';
    set(cb, 'Color', 'w');
    cb.Label.Color = 'k';

    xlabel(ax, 'x'); ylabel(ax, 'y'); zlabel(ax, 'z');
    set(ax, 'Color', 'w', 'XColor', 'k', 'YColor', 'k', 'ZColor', 'k');
    title(ax, sprintf('%s - 3D pattern at %.0f MHz (peak %.2f dBi)', ...
        label, metrics.frequencies / 1e6, metrics.peak_gain_dbi), ...
        'Interpreter', 'none', 'Color', 'k');

    if nargin >= 3 && ~isempty(basePath)
        save_figure(fig, basePath, cfg);
    end
end
