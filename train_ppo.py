from stable_baselines3 import PPO
from env_ev_pedal import EVAccelEnv

# Replace with your actual scenario names from Signal Editor
SCENARIOS = [
    "downhill", "downhill_headwind", "downhill_tailwind",
    "headwind", "mixed", "tailwind",
    "uphill", "uphill_headwind", "uphill_tailwind"
]


env = EVAccelEnv(scenarios=SCENARIOS, Ts=0.01, ep_time=5.0)

model = PPO(
    "MlpPolicy", env,
    learning_rate=3e-4,
    n_steps=2048,
    batch_size=256,
    gamma=0.995,
    gae_lambda=0.95,
    clip_range=0.2,
    ent_coef=0.0,
    verbose=1
)

print("\nStarting training for 100,000 timesteps...")
model.learn(total_timesteps=100_000)
model.save("ppo_ev_accel_test")

print("Training complete. Model saved.")

