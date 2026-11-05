function openems_matlab_smoke()
% Verify that the openEMS MATLAB interface drives a real solve under R2026b.

addpath('/home/Monke/opt/openEMS/share/CSXCAD/matlab');
addpath('/home/Monke/opt/openEMS/share/openEMS/matlab');
setenv('PATH', ['/home/Monke/opt/openEMS/bin:' getenv('PATH')]);

unit = 1e-3;
f0 = 865e6;

FDTD = InitFDTD('NrTS', 200, 'EndCriteria', 1e-4);
FDTD = SetGaussExcite(FDTD, f0, 0.4e9);
FDTD = SetBoundaryCond(FDTD, ...
    {'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8', 'PML_8'});

CSX = InitCSX();
mesh.x = -150:25:150;
mesh.y = -150:25:150;
mesh.z = -200:25:200;
CSX = DefineRectGrid(CSX, unit, mesh);

CSX = AddExcitation(CSX, 'excite', 0, [0 0 1]);
CSX = AddBox(CSX, 'excite', 10, [-5 -5 -5], [5 5 5]);

SimPath = fullfile(tempdir, 'openems_matlab_smoke');
if exist(SimPath, 'dir')
    rmdir(SimPath, 's');
end
mkdir(SimPath);

WriteOpenEMS(fullfile(SimPath, 'model.xml'), FDTD, CSX);
RunOpenEMS(SimPath, 'model.xml', '--engine=multithreaded', struct('Silent', 0));

fprintf('MATLAB openEMS API: solve completed\n');
end
