import random
import matplotlib.pyplot as plt

random.seed(123) # Set seed for reproductability of results
delta = [0.05, 0.01, 0.002]


def trajectories(dt):
    W = [0.0]
    t = 0
    i = 0
    t_grid = [0]

    while t < 1:
        W.append(W[i] + dt ** 0.5 * random.gauss(mu=0, sigma=1))
        i += 1
        t += dt
        t_grid.append(t)

    return t_grid, W

plt.figure(figsize=(10, 5))

for dt in delta:
    t_vals, w_vals = trajectories(dt)
    plt.plot(t_vals, w_vals, label=f"dt = {dt}", linewidth=1.2)

plt.title("Brownian Motion Trajectories")
plt.xlabel("Time t")
plt.ylabel("W(t)")
plt.axhline(0, color="black", linestyle="--", linewidth=0.8)
plt.grid(True, alpha=0.3)
plt.legend()

plt.show()