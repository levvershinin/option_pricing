import random
import matplotlib.pyplot as plt
import math
import statistics

random.seed(123) # Set seed for reproductability of results


# Simulate price trajectories using direct formula

def trajectories(r, x, sigma, T, option='european', N=500):

    if option == 'european':
        S = x * math.exp((r - 1 / 2 * sigma ** 2) * T + sigma * T ** 0.5 * random.gauss(mu=0, sigma=1))

        return S

    elif option == 'barrier' or option == 'asian':
        S = [0.0] * (N + 1)
        S[0] = x
        W = [0.0] * (N + 1)
        dt = T/N
        t = 0
        i = 0
        t_grid = [0]

        while i < N:
            t += dt
            W[i + 1] = W[i] + dt ** 0.5 * random.gauss(mu=0, sigma=1) # simulate BM path
            S[i + 1] = S[0] * math.exp((r - 1 / 2 * sigma ** 2) * t + sigma * W[i + 1])
            t_grid.append(t)
            i += 1

        return t_grid, S


# Price European Options

def european(K, T, r, sigma, x, type='call', M=10000):
    payoffs = [0.0] * M

    for m in range(M):
        S_T = trajectories(r, x, sigma, T, "european")

        if type == 'call':
            payoffs[m] = max(S_T - K, 0.0)
        elif type == 'put':
            payoffs[m] = max(K - S_T, 0.0)

    price = math.exp((-1) * r * T) * statistics.mean(payoffs)
    return price


# Price Barrier Options

def barrier(B, K, T, r, sigma, x, type='call', barrier='in', M=10000):
    payoffs = [0.0] * M

    for m in range(M):
        S = trajectories(r, x, sigma, T, "barrier")[1]
        S_T = S[-1]

        if B >= x:
            hit = any(p >= B for p in S)
        else:
            hit = any(p <= B for p in S)

        active = hit if barrier == 'in' else not hit

        if active:
            if type == 'call':
                payoffs[m] = max(S_T - K, 0.0)
            elif type == 'put':
                payoffs[m] = max(K - S_T, 0.0)

    price = math.exp((-1) * r * T) * statistics.mean(payoffs)
    return price


# Price Asian Option

def asian(T, r, sigma, x, type='call', strike='avg_price', K=0, M=10000):
    payoffs = [0.0] * M

    for m in range(M):
        S = trajectories(r, x, sigma, T, "asian")[1]
        S_T = S[-1]

        if strike == 'avg_price' and type == 'call':
            payoffs[m] = max(float(statistics.mean(S)) - K, 0.0)
        elif strike == 'avg_price' and type == 'put':
            payoffs[m] = max(K - float(statistics.mean(S)), 0.0)
        elif strike == 'avg_strike' and type == 'call':
            payoffs[m] = max(S_T - float(statistics.mean(S)), 0.0)
        elif strike == 'avg_strike' and type == 'put':
            payoffs[m] = max(float(statistics.mean(S)) - S_T, 0.0)

    price = math.exp((-1) * r * T) * statistics.mean(payoffs)
    return price

# Inputs

T = 0.5
r = 0.02
sigma = 0.2
x = 100

# Results

print(f'Price of European Call: {european(80, T, r, sigma, x):.4f}')
print(f'Price of European Put: {european(120, T, r, sigma, x, "put"):.4f}')
print(f'Price of Barrier Down-and-Out Call: {barrier(85, 80, T, r, sigma, x, "call", "out"):.4f}')
print(f'Price of Barrier Up-and-In Put: {barrier(115, 120, T, r, sigma, x, "put", "in"):.4f}')
print(f"Price of Asian Call (average price): {asian(T, r, sigma, x, 'call', 'avg_price', 100):.4f}")
print(f"Price of Asian Put (average strike): {asian(T, r, sigma, x, 'put', 'avg_strike'):.4f}")

# In case you want to visualize GBM path

# plt.figure(figsize=(10, 5))
#
# t_vals, s_vals = trajectories(0.02, 100, 0.2, 0.5, 'barrier', 500)
# plt.plot(t_vals, s_vals, linewidth=1.2)
#
# plt.title("Geometric Brownian Motion Trajectories")
# plt.xlabel("Time t")
# plt.ylabel("S(t)")
# plt.axhline(100, color="black", linestyle="--", linewidth=0.8)
# plt.grid(True, alpha=0.3)
# plt.legend()
#
# plt.show()