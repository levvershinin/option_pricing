import random
import matplotlib.pyplot as plt
import math

random.seed(123) # Set seed for reproductability of results


def bm_simulation(rho, T, N=500):
    Z_s = [0.0] * (N + 1)
    Z_v = [0.0] * (N + 1)
    Z_indep = [0.0] * (N + 1)
    dt = T / N
    t = 0
    i = 0

    while i < N:
        Z_v[i] = random.gauss(mu=0, sigma=1)
        Z_indep[i] = random.gauss(mu=0, sigma=1)
        Z_s[i] = rho * Z_v[i] + (1 - rho ** 2) ** 0.5 * Z_indep[i]

        t += dt
        i += 1

    return Z_s, Z_v, Z_indep
# Simulate Trajectories using Partial Truncation Euler scheme

def trajectories_heston_parteuler(S_0, v_0, r, theta, kappa, sigma_2, Z_v, Z_s, T, N=500):
    """
    S_0     - starting price
    v_0     - starting variance
    r       - risk-free rate
    sigma_2 - volatility of variance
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
        dW_v = dt ** 0.5 * Z_v[i]
        dW_s = dt ** 0.5 * Z_s[i]

        # use max(v[i], 0.0) - as Euler approximation can push dispersion < 0
        v[i + 1] = v[i] + kappa * (theta - v[i]) * dt + sigma_2 * max(v[i], 0.0) ** 0.5 * dW_v
        S[i + 1] = S[i] + r * S[i] * dt + max(v[i], 0.0) ** 0.5 * S[i] * dW_s

        t += dt
        t_grid.append(t)
        i += 1

    return S, v, t_grid


# Simulate Trajectories using Full Truncated Euler + trapezium method
def trajectories_heston_fulleuler(S_0, v_0, r, theta, kappa, rho, sigma_2, Z_v, Z_indep, T, N=500):
    """
    S_0     - starting price
    v_0     - starting variance
    r       - risk-free rate
    sigma_2 - volatility of variance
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
        dW_s = dt ** 0.5 * Z_indep[i]
        dW_v = dt ** 0.5 * Z_v[i]

        # use max(v[i], 0.0) - as Euler approximation can push dispersion < 0
        v[i + 1] = v[i] + kappa * (theta - max(v[i], 0.0)) * dt + sigma_2 * max(v[i], 0.0) ** 0.5 * dW_v
        S[i + 1] = S[i] * math.exp((r - (max(v[i + 1], 0.0) + max(v[i], 0.0)) / 4 - rho * kappa * theta / sigma_2 + rho * kappa * (max(v[i + 1], 0.0) + max(v[i], 0.0)) / (2 * sigma_2)) * dt + ((1 - rho ** 2) * (max(v[i + 1], 0.0) + max(v[i], 0.0)) / 2) ** 0.5 * dW_s + rho / sigma_2 * (max(v[i + 1], 0.0) - max(v[i], 0.0)))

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

# Generate random variables sets for comparability of methods

Z_s, Z_v, Z_indep = bm_simulation(rho, T)

# Plot trajectories

s_vals, _, t_vals = trajectories_heston_parteuler(S_0, v_0, r, theta, kappa, sigma_2, Z_v, Z_s, T)

s_vals_2, _, _ = trajectories_heston_fulleuler(S_0, v_0, r, theta, kappa, rho, sigma_2, Z_v, Z_indep, T)

diff_vals = [s2 - s1 for s1, s2 in zip(s_vals, s_vals_2)]

fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(10, 7), sharex=True
)

ax1.plot(t_vals, s_vals, linewidth=1.3, label="Partial Euler", alpha=0.85)
ax1.plot(
    t_vals,
    s_vals_2,
    linewidth=1.3,
    linestyle="--",
    label="Full Truncation + Trapezoidal",
)
ax1.set_title("Price trajectories and discretization difference (Heston model)")
ax1.set_ylabel("Price S(t)")
ax1.axhline(S_0, color="black", linestyle=":", linewidth=0.8)
ax1.grid(True, alpha=0.3)
ax1.legend()

ax2.plot(
    t_vals, diff_vals, color="crimson", linewidth=1.2, label="Difference (Trap - Euler)"
)
ax2.fill_between(t_vals, diff_vals, 0, color="crimson", alpha=0.15)
ax2.axhline(0, color="black", linestyle="--", linewidth=0.8)
ax2.set_xlabel("Time t")
ax2.set_ylabel("ΔS (Trap - Euler)")
ax2.grid(True, alpha=0.3)
ax2.legend()

plt.tight_layout()
plt.show()