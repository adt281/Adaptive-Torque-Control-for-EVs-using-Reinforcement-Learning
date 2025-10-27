import matlab.engine

mdl = "IPMSMAxleDriveEVDQ"   # use your .slx name without extension
Ts = 0.002
ep_time = 1.0

eng = matlab.engine.start_matlab()
h = eng.init_ev_noedit(mdl, Ts, 0.0, ep_time, nargout=1)

for k in range(int(ep_time/Ts)):
    # 50% accelerator, no brake, mild load
    out = eng.step_ev_noedit(h, 0.5, 0.0, 2.0, 5.0, nargout=1)
    h = out['h']
    Te = float(out['Te']); w = float(out['w'])
    if k % 50 == 0:
        print(f"t={k*Ts:.3f}s  Te={Te:.2f} Nm  w={w:.2f} rad/s")

print("done")
