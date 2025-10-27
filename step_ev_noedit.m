function out = step_ev_noedit(h, acc, brk, incline_deg, wind_mps)
assignin('base','Acc',acc);
assignin('base','Brk',brk);
assignin('base','In',incline_deg);
assignin('base','Wi',wind_mps);

sIn = Simulink.SimulationInput(h.model);
sIn = sIn.setModelParameter('StartTime',num2str(h.t), ...
                            'StopTime', num2str(h.t + h.Ts));
if ~isempty(h.x); sIn = sIn.setInitialState(h.x); end
simOut = sim(sIn);

h.t = h.t + h.Ts;
h.x = simOut.xFinal;

L = simOut.logsout;
Te   = tryPick(L, {'Te','Torque','EM_torque','MotorTorque'});
w    = tryPick(L, {'w','omega','MotorSpeed','Speed_mech'});
Pbat = tryPick(L, {'Pbat','BatteryPower','ElecPower'});
Treq = tryPick(L, {'Treq','TorqueRef','CmdTorque','Acc_trqR'}, NaN);

out = struct('h',h,'names',{arrayfun(@(x)x.Name,L,'uni',false)}, ...
             'Te',Te,'w',w,'Pbat',Pbat,'Treq',Treq, ...
             'done', h.t >= h.t_end);
end

function v = tryPick(L, keys, defaultVal)
v = [];
for k = 1:numel(keys)
    if L.isMember(keys{k})
        v = L.get(keys{k}).Values.Data(end); break
    end
end
if isempty(v), if nargin==3, v = defaultVal; else, v = NaN; end, end
end
