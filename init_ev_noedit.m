function h = init_ev_noedit(model, Ts, t0, t1)
load_system(model);
set_param(model,'FastRestart','on');
h = struct('model',model,'Ts',Ts,'t',t0,'t_end',t1,'x',[]);
end
