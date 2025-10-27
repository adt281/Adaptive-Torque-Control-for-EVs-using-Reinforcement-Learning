import gymnasium as gym
import numpy as np
import matlab.engine
import random

MODEL = "IPMSMAxleDriveEVDQ"  # Name of your Simulink model without .slx
SIGEDIT_PATH = f"{MODEL}/IPMSMAxleDriveEVInputs"   # Path to Signal Editor block

class EVAccelEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, scenarios, Ts=0.01, ep_time=5.0):
        super().__init__()
        self.scenarios = scenarios
        self.Ts = Ts
        self.ep_time = ep_time
        self.steps = int(ep_time / Ts)

        # Normalization constants (adjust if necessary)
        self.Treq_max = 300.0   # Torque normalization
        self.w_max = 800.0      # Motor speed normalization (rad/s)

        # RL action and observation spaces
        self.action_space = gym.spaces.Box(low=0.0, high=1.0, shape=(1,), dtype=np.float32)
        self.observation_space = gym.spaces.Box(low=-2.0, high=2.0, shape=(3,), dtype=np.float32)

        print("Starting MATLAB engine...")
        self.eng = matlab.engine.start_matlab()
        self.h = self.eng.init_ev_noedit(MODEL, Ts, 0.0, ep_time, nargout=1)

        self.prev_Te = 0.0
        self.prev_acc = 0.0
        self.k = 0

    def _obs_arr(self, Treq, Te, w):
        load = (Treq - Te) / max(abs(Treq), 1e-3)
        return np.array([
            Treq / self.Treq_max,
            load,
            w / self.w_max
        ], dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        scen = random.choice(self.scenarios)
        print(f"\n🔄 Starting new episode with scenario: {scen}")
        self.eng.set_param(SIGEDIT_PATH, 'ActiveScenario', scen, nargout=0)

        self.h = self.eng.reset_ev_noedit(self.h, 0.0, nargout=1)
        self.prev_Te = 0.0
        self.prev_acc = 0.0
        self.k = 0

        # Priming step
        out = self.eng.step_ev_noedit(self.h, 0.0, 0.0, 0.0, 0.0, nargout=1)
        self.h = out['h']
        Treq, Te, w = float(out['Treq']), float(out['Te']), float(out['w'])
        return self._obs_arr(Treq, Te, w), {}

    def step(self, action):
        acc = float(np.clip(action[0], 0.0, 1.0))
        out = self.eng.step_ev_noedit(self.h, acc, 0.0, 0.0, 0.0, nargout=1)
        self.h = out['h']

        Treq, Te, w = float(out['Treq']), float(out['Te']), float(out['w'])
        obs = self._obs_arr(Treq, Te, w)

        dTe = Te - self.prev_Te
        dacc = acc - self.prev_acc
        reward = -((Te - Treq)**2 + 0.05 * (dTe**2) + 0.01 * (dacc**2))

        self.prev_Te = Te
        self.prev_acc = acc
        self.k += 1

        done = self.k >= self.steps
        return obs, float(reward), done, False, {"Treq": Treq, "Te": Te, "w": w, "acc": acc}
