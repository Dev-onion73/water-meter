% material_color.m
% Display colour per material key. Display only: these colours carry no
% electromagnetic meaning.

function rgb = material_color(key)

    switch key
        case {'concrete_M25', 'concrete_M30'}
            rgb = [0.72 0.72 0.70];
        case 'steel_Fe500D'
            rgb = [0.45 0.20 0.15];
        case 'steel_mild_lid'
            rgb = [0.35 0.38 0.42];
        case 'concrete_paver'
            rgb = [0.80 0.68 0.50];
        case {'S1', 'S2', 'S3'}
            rgb = [0.55 0.40 0.25];
        case 'C1'
            % Concrete surround: lighter than the pit concrete so the two
            % remain distinguishable.
            rgb = [0.90 0.90 0.88];
        case 'air'
            rgb = [0.55 0.75 0.95];
        otherwise
            rgb = [0.6 0.6 0.6];
    end
end
