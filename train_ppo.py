from stable_baselines3 import PPO
from env_ev_pedal import EVAccelEnv
from stable_baselines3.common.callbacks import BaseCallback

# Replace with your actual scenario names from Signal Editor
SCENARIOS = [
    "downhill", "downhill_headwind", "downhill_tailwind",
    "headwind", "mixed", "tailwind",
    "uphill", "uphill_headwind", "uphill_tailwind"
]

# === 1. Create environment ===
env = EVAccelEnv(scenarios=SCENARIOS, Ts=0.01, ep_time=5.0)

# === 2. Create model with faster updates ===
model = PPO(
    "MlpPolicy", env,
    learning_rate=3e-4,
    n_steps=256,      # Reduced from 2048 to see logs more often
    batch_size=256,
    gamma=0.995,
    gae_lambda=0.95,
    clip_range=0.2,
    ent_coef=0.0,
    verbose=1
)

# === 3. Add callback for progress printing ===
class PrintCallback(BaseCallback):
    def _on_step(self) -> bool:
        if self.n_calls % 500 == 0:
            print(f"Step: {self.n_calls}, Latest reward: {self.locals['rewards']}")
        return True

callback = PrintCallback()

# === 4. Start training ===
print("\nStarting training for 100,000 timesteps...")
model.learn(total_timesteps=100_000, callback=callback)
model.save("ppo_ev_accel_test")

print("Training complete. Model saved.")
