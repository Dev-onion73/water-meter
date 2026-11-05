% run_pit.m
% Builds, validates, exports and reports one pit environment.
%
%   model = run_pit('R1','S1')
%   model = run_pit('R2','S2', struct('variant','R2-02'))
%   model = run_pit('I1','S3', struct('plot',false,'export',false))
%
% A case whose validation does not pass raises an error unless 'strict' is off.

function model = run_pit(pitId, soilId, opts)

    if nargin < 2 || isempty(soilId)
        soilId = 'S2';
    end
    if nargin < 3 || isempty(opts)
        opts = struct();
    end

    opts = apply_defaults(opts);
    cfg = project_config();
    ensure_folders(cfg);

    % Belt and braces: no figure may ever be displayed, whatever the caller set.
    set(0, 'DefaultFigureVisible', 'off');

    tStart = tic;

    if isfield(opts, 'variant') && ~isempty(opts.variant)
        fprintf('\n=== building %s %s (%s) ===\n', upper(pitId), ...
            upper(soilId), opts.variant);
    else
        fprintf('\n=== building %s %s ===\n', upper(pitId), upper(soilId));
    end

    scene = create_pit(pitId, soilId, opts);
    validation = validate_geometry(scene, opts.verbose);
    name = case_name(scene);

    if opts.save
        path = save_model(scene, validation, cfg);
        if opts.verbose
            fprintf('  model: %s\n', path);
        end
    end

    if opts.export
        export_simulation_data(scene, cfg);
        export_stl(scene, cfg, opts.verbose);
    end

    if opts.report
        paths = generate_geometry_report(scene, validation, cfg);
        if opts.verbose
            fprintf('  report: %s\n', paths.report);
        end
    end

    if opts.plot
        plot_all(scene, cfg, opts.verbose);
    end

    elapsed = toc(tStart);

    model.name = name;
    model.scene = scene;
    model.validation = validation;
    model.elapsed_s = elapsed;

    fprintf('=== %s: %s (%d passed, %d warnings, %d failed) in %.1f s ===\n', ...
        name, validation.status, validation.n_pass, ...
        validation.n_warn, validation.n_fail, elapsed);

    if opts.strict && ~strcmp(validation.status, 'PASS')
        error('run_pit:validation', 'Validation failed for %s.', name);
    end
end

function opts = apply_defaults(opts)

    if ~isfield(opts, 'variant')
        opts.variant = [];
    end

    defaults = struct('save', true, 'export', true, 'report', true, ...
                      'plot', true, 'verbose', true, 'strict', true);

    names = fieldnames(defaults);
    for k = 1:numel(names)
        if ~isfield(opts, names{k})
            opts.(names{k}) = defaults.(names{k});
        end
    end
end

function ensure_folders(cfg)

    folders = {cfg.paths.models, cfg.paths.figures, cfg.paths.reports, ...
               cfg.paths.stl, cfg.paths.material_data};

    for k = 1:numel(folders)
        if ~exist(folders{k}, 'dir')
            mkdir(folders{k});
        end
    end
end

function plot_all(scene, cfg, verbose)

    if nargin < 3
        verbose = true;
    end

    name = case_name(scene);
    figDir = cfg.paths.figures;

    plot_pit(scene, struct('save', fullfile(figDir, [name '_assembly'])));
    plot_pit_cutaway(scene, struct('save', fullfile(figDir, [name '_cutaway'])));
    plot_material_regions(scene, struct('save', fullfile(figDir, [name '_materials'])));
    plot_dimensions(scene, struct('save', fullfile(figDir, [name '_dimensions'])));

    if scene.config.reinforcement.enabled
        plot_reinforcement(scene, struct('save', fullfile(figDir, [name '_rebar'])));
    end

    fig = plot_roof_assembly(scene, struct('save', fullfile(figDir, [name '_roof'])));
    if isempty(fig) && verbose
        fprintf('  figures: no roof assembly to draw for this configuration\n');
    end

    if verbose
        fprintf('  figures: written to %s\n', figDir);
    end
end
