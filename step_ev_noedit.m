function out = step_ev_noedit(h, acc, brk, incline_deg, wind_mps)
assignin('base','Acc',acc);
assignin('base','Brk',brk);
assignin('base','In',incline_deg);
assignin('base','Wi',wind_mps);

sIn = Simulink.SimulationInput(h.model);
sIn = sIn.setModelParameter('StartTime', num2str(h.t), ...
                            'StopTime',  num2str(h.t + h.Ts));
simOut = sim(sIn);
h.t = h.t + h.Ts;

L = [];
if isprop(simOut,'logsout'), L = simOut.logsout; end

names = {};
if isa(L,'Simulink.SimulationData.Dataset')
    names = cell(1,L.numElements);
    for i = 1:L.numElements
        names{i} = L.getElement(i).Name;
    end
end

Treq = pick_ds(L, {'torque_ref'}, NaN);
Te   = pick_ds(L, {'torque_estim'}, NaN);

% speed (rpm -> rad/s), robust to newline in name
w = NaN;
rpm = pick_ds(L, {'Measured rotor mechanical velocity [rpm]', ...
                  sprintf('Measured rotor\nmechanical velocity [rpm]')}, NaN);
if isnan(rpm)
    rpm = pick_rpm_fuzzy(L);  % fallback by substring match
end
if ~isnan(rpm)
    w = rpm * 2*pi/60;
end

Pbat = NaN;

out = struct('h',h, 'names',{names}, 'Te',Te, 'w',w, 'Pbat',Pbat, ...
             'Treq',Treq, 'done', h.t >= h.t_end);
end

function v = pick_ds(ds, keys, defaultVal)
v = [];
if isa(ds,'Simulink.SimulationData.Dataset')
    for k = 1:numel(keys)
        try
            elem = ds.getElement(keys{k});
            v = elem.Values.Data(end);
            return
        catch
        end
    end
end
if isempty(v)
    if nargin>=3, v = defaultVal; else, v = NaN; end
end
end

function rpm = pick_rpm_fuzzy(ds)
rpm = NaN;
if ~isa(ds,'Simulink.SimulationData.Dataset'), return; end
for i = 1:ds.numElements
    nm = ds.getElement(i).Name;
    nm = lower(strrep(nm, sprintf('\n'), ' ')); % normalize newline to space
    if contains(nm,'mechanical velocity') && contains(nm,'rpm')
        vals = ds.getElement(i).Values.Data;
        if ~isempty(vals)
            rpm = vals(end);
            return
        end
    end
    if contains(nm,'rpm') && contains(nm,'rotor')
        vals = ds.getElement(i).Values.Data;
        if ~isempty(vals)
            rpm = vals(end);
            return
        end
    end
end
end
