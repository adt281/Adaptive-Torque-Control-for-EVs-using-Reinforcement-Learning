import numpy as np
import matplotlib.pyplot as plt
import matlab.engine

eng = matlab.engine.start_matlab()

out = eng.eval_run('IPMSMAxleDriveEVDQ', 0.01, 5.0, 'mixed', nargout=1)

t      = np.array(out['t']).flatten()
torque = np.array(out['torque']).flatten()
speed  = np.array(out['speed']).flatten()

# strong smooth to show contrast
K = 150
torque_s = np.convolve(torque, np.ones(K)/K, mode='same')
speed_s  = np.convolve(speed,  np.ones(K)/K, mode='same')

plt.figure()
plt.plot(t, torque,  linewidth=0.7, label='raw')
plt.plot(t, torque_s, linewidth=3.0, label='smooth')
plt.xlabel("Time (seconds)")
plt.ylabel("Torque (Nm)")
plt.xlim(0, 5.0)
plt.legend()

plt.figure()
plt.plot(t, speed,  linewidth=0.7, label='raw')
plt.plot(t, speed_s, linewidth=3.0, label='smooth')
plt.xlabel("Time (seconds)")
plt.ylabel("Speed (rad/s)")
plt.xlim(0, 5.0)
plt.legend()

plt.show()
