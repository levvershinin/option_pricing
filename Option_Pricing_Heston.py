import random
import math
import statistics

random.seed(123) # Set seed for reproductability of results


def trajectories_heston_fulleuler(S_0, v_0, r, theta, kappa, rho, sigma_2, T, N=500):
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
    dt = T / N
    t = 0
    i = 0
    t_grid = [0]

    while i < N:
        Z_v = random.gauss(mu=0, sigma=1)
        Z_indep = random.gauss(mu=0, sigma=1)
        dW_s = dt ** 0.5 * Z_indep
        dW_v = dt ** 0.5 * Z_v

        # use max(v[i], 0.0) - as Euler approximation can push variance < 0
        v[i + 1] = v[i] + kappa * (theta - max(v[i], 0.0)) * dt + sigma_2 * max(v[i], 0.0) ** 0.5 * dW_v
        S[i + 1] = S[i] * math.exp((r - (max(v[i + 1], 0.0) + max(v[i], 0.0)) / 4
                                    - rho * kappa * theta / sigma_2
                                    + rho * kappa * (max(v[i + 1], 0.0) + max(v[i], 0.0)) / (2 * sigma_2)) * dt
                                      + ((1 - rho ** 2) * (max(v[i + 1], 0.0) + max(v[i], 0.0)) / 2) ** 0.5 * dW_s
                                      + rho / sigma_2 * (max(v[i + 1], 0.0) - max(v[i], 0.0)))

        t += dt
        t_grid.append(t)
        i += 1

    return S, v, t_grid

def european(K, S_0, v_0, r, theta, kappa, rho, sigma_2, T, type='call', M=10000, N=500):
    payoffs = [0.0] * M

    for m in range(M):
        S = trajectories_heston_fulleuler(S_0, v_0, r, theta, kappa, rho, sigma_2, T, N)[0]
        S_T = S[-1]

        if type == 'call':
            payoffs[m] = max(S_T - K, 0.0)
        elif type == 'put':
            payoffs[m] = max(K - S_T, 0.0)

    price = math.exp((-1) * r * T) * statistics.mean(payoffs)
    return price

# Inputs

S_0 = 100
v_0 = 0.09
r = 0.02
theta = 0.09
kappa = 1
rho = -0.6
sigma_2 = 0.4
T = 1

# Results

print(f"European Call Option price: {european(100, S_0, v_0, r, theta, kappa, rho, sigma_2, T, 'call'):.4f}")
print(f"European Put Option price: {european(80, S_0, v_0, r, theta, kappa, rho, sigma_2, T, 'put'):.4f}")