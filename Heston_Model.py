import random
import matplotlib.pyplot as plt

random.seed(123) # Set seed for reproductability of results


# Simulate Trajectories using Euler scheme

def trajectories_heston(S_0, v_0, r, theta, kappa, rho, sigma_2, T, N=500):
    """
    S_0     - starting price
    v_0     - starting dispersion
    r       - risk-free rate
    sigma_2 - volatility of dispersion
    theta   - long-term average level
    kappa   - speed of return to long-term average
    rho     - correlation of BM
    """
    S = [0.0] * (N + 1)
    S[0] = S_0
    v = [0.0] * (N + 1)
    v[0] = v_0
    dt = T/N
    t = 0
    i = 0
    t_grid = [0]

    while i < N:
        Z_1 = random.gauss(mu=0, sigma=1)
        Z_2 = rho * Z_1 + (1 - rho ** 2) ** 0.5 * random.gauss(mu=0, sigma=1)
        dW_1 = dt ** 0.5 * Z_1
        dW_2 = dt ** 0.5 * Z_2

        # use max(v[i], 0.0) - as Euler approximation can push dispersion < 0
        v[i + 1] = v[i] + kappa * (theta - v[i]) * dt + sigma_2 * max(v[i], 0.0) ** 0.5 * dW_2
        S[i + 1] = S[i] + r * S[i] * dt + max(v[i], 0.0) ** 0.5 * S[i] * dW_1

        t += dt
        t_grid.append(t)
        i += 1

    return S, v, t_grid

# Inputs

S_0 = 100
v_0 = 0.09
r = 0.02
theta = 0.09
kappa = 1
rho = -0.6
sigma_2 = 0.4
T = 1

# Plot trajectories

plt.figure(figsize=(10, 5))

s_vals, _, t_vals = trajectories_heston(S_0, v_0, r, theta, kappa, rho, sigma_2, T)

plt.plot(t_vals, s_vals, linewidth=1.2)

plt.title("Price trajectories under Heston model")
plt.xlabel("Time t")
plt.ylabel("S(v, t)")
plt.axhline(100, color="black", linestyle="--", linewidth=0.8)
plt.grid(True, alpha=0.3)
plt.legend()

plt.show()