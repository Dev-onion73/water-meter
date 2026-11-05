% finding.m
% One validation result record.

function f = finding(check, status, detail)

    if ~any(strcmp(status, {'PASS', 'FAIL', 'WARN'}))
        error('finding:status', 'Unsupported status "%s".', status);
    end

    f.check  = check;
    f.status = status;
    f.detail = detail;
end
