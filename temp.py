
from env_ev_pedal import EVAccelEnv
SCENARIOS = ["downhill","downhill_headwind","downhill_tailwind","headwind","mixed","tailwind","uphill","uphill_headwind","uphill_tailwind"]
env = EVAccelEnv(scenarios=SCENARIOS, Ts=0.01, ep_time=1.0)
obs, _ = env.reset()
for i in range(10):
    obs, r, done, trunc, info = env.step([0.3])
    print(i, info["Treq"], info["Te"], info["w"])
print("ok")
