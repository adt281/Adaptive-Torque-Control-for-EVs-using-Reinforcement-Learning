import gymnasium as gym
import numpy as np
import matlab.engine
import random
import time

MODEL = "IPMSMAxleDriveEVDQ"
SIGEDIT_PATH = f"{MODEL}/Inputs"  # exact name you confirmed

MATLAB_STEP_TIMEOUT = 20.0  # seconds per engine call

class EVAccelEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, scenarios, Ts=0.01, ep_time=5.0):
        super().__init__()
        self.scenarios = list(scenarios)
        self.Ts = float(Ts)
        self.ep_time = float(ep_time)
        self.steps = int(round(self.ep_time / self.Ts))

        # normalization (tune later if needed)
        self.Treq_max = 300.0   # Nm
        self.w_max = 800.0      # rad/s clamp

        # RL spaces
        self.action_space = gym.spaces.Box(low=0.0, high=1.0, shape=(1,), dtype=np.float32)
        self.observation_space = gym.spaces.Box(low=-2.0, high=2.0, shape=(3,), dtype=np.float32)

        # start MATLAB
        print("Starting MATLAB engine...")
        self.eng = matlab.engine.start_matlab()

        # headless, no viewers, no SDI overhead
        self.eng.eval("Simulink.sdi.clear; Simulink.sdi.setAutoArchiveMode(false);", nargout=0)
       # optional optimization: safe mode setup
        try:
            self.eng.set_param(MODEL, 'SimulationMode', 'normal', nargout=0)
        except:
            pass



        # init helper
        self.h = self.eng.init_ev_noedit(MODEL, self.Ts, 0.0, self.ep_time, nargout=1)

        self.prev_Te = 0.0
        self.prev_acc = 0.0
        self.k = 0
        self._rng = np.random.default_rng()

    # ----- internal helpers -----
    def _safe_result(self, future, where="step"):
        try:
            return future.result(MATLAB_STEP_TIMEOUT)
        except Exception as e:
            raise RuntimeError(f"MATLAB call timeout/failure in {where}: {e}")

    def _obs_arr(self, Treq, Te, w):
        # derived load
        denom = max(abs(Treq), 1e-3)
        load = (Treq - Te) / denom
        # normalize
        o0 = float(np.clip(Treq / self.Treq_max, -2.0, 2.0))
        o1 = float(np.clip(load, -2.0, 2.0))
        o2 = float(np.clip(w / self.w_max, -2.0, 2.0))
        return np.array([o0, o1, o2], dtype=np.float32)

    def _set_scenario(self, scen_name: str):
        # switch Signal Editor active scenario
        self.eng.set_param(SIGEDIT_PATH, 'ActiveScenario', scen_name, nargout=0)

    # ----- Gym API -----
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self._rng = np.random.default_rng(seed)

        scen = self._rng.choice(self.scenarios).item()
        print(f"\nStarting new episode with scenario: {scen}")
        self._set_scenario(scen)

        # reset MATLAB-side handle
        self.h = self.eng.reset_ev_noedit(self.h, 0.0, nargout=1)
        self.prev_Te = 0.0
        self.prev_acc = 0.0
        self.k = 0

        # prime one step at zero accel (async + timeout)
        fut = self.eng.step_ev_noedit(self.h, 0.0, 0.0, 0.0, 0.0, nargout=1, background=True)
        out = self._safe_result(fut, "reset/prime")
        self.h = out["h"]
        # robust cast (handle NaNs gracefully)
        Treq = float(out.get("Treq", 0.0))
        Te   = float(out.get("Te",   0.0))
        w    = float(out.get("w",    0.0))  # already rad/s in your step_ev

        return self._obs_arr(Treq, Te, w), {}

    def step(self, action):
        # clip action
        acc = float(np.clip(action[0], 0.0, 1.0))

        # one sim step (async + timeout)
        fut = self.eng.step_ev_noedit(self.h, acc, 0.0, 0.0, 0.0, nargout=1, background=True)
        out = self._safe_result(fut, "step")

        self.h = out["h"]
        Treq = float(out.get("Treq", 0.0))
        Te   = float(out.get("Te",   0.0))
        w    = float(out.get("w",    0.0))

        obs = self._obs_arr(Treq, Te, w)

        dTe  = Te - self.prev_Te
        dacc = acc - self.prev_acc
        reward = -((Te - Treq)**2 + 0.05*(dTe**2) + 0.01*(dacc**2))

        self.prev_Te = Te
        self.prev_acc = acc
        self.k += 1
        done = self.k >= self.steps

        info = {"Treq": Treq, "Te": Te, "w": w, "acc": acc}
        return obs, float(reward), bool(done), False, info
