from env_ev_pedal import EVAccelEnv
from time import time

SCENARIOS = ["downhill", "headwind", "uphill"]

env = EVAccelEnv(scenarios=SCENARIOS, Ts=0.01, ep_time=1.0)

obs, _ = env.reset()
print("Initial obs:", obs)

t0 = time()
for i in range(100):
    obs, reward, done, _, info = env.step([0.5])  # constant throttle
    if i % 10 == 0:
        print(f"Step {i}: w={info['w']}, Treq={info['Treq']}, Te={info['Te']}")
    if done:
        break
t1 = time()
print("Done. Time elapsed:", t1 - t0, "seconds")
