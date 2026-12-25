# StudySandbox

Two small Python scripts for learning Monte Carlo simulation in finance. The first draws random Brownian motion paths. The second turns such paths into stock prices and uses them to price European and barrier options.

| File | What it does | Output |
|---|---|---|
| `BM_Simulation.py` | Simulates Brownian motion on $[0, 1]$ with three different step sizes | A chart with three paths |
| `Barrier_Option_Pricing.py` | Prices European and barrier options by Monte Carlo | Four prices in the console |

The simulation uses only Python's standard library (`random`, `math`, `statistics`), with no NumPy, so every step is visible in the code.

## Setup

You need Python 3.6 or newer and `matplotlib`:

```bash
pip install matplotlib
```

Both scripts import `matplotlib`, so the pricing script needs it too, even though its chart is commented out.

## How to run

```bash
python BM_Simulation.py
python Barrier_Option_Pricing.py
```

The first opens a chart window. The second prints four prices and takes several seconds, because it simulates 20,000 full price paths.

---

## 1. `BM_Simulation.py`

### Idea

Brownian motion $W(t)$ is a continuous random path that starts at zero. Over a short time $\Delta t$ it moves by a normally distributed random amount:

$$
W_{t+\Delta t} = W_t + \sqrt{\Delta t}\, Z, \qquad Z \sim \mathcal{N}(0, 1), \qquad W_0 = 0
$$

The step is scaled by $\sqrt{\Delta t}$, not $\Delta t$, because the *variance* of Brownian motion grows in line with time: $\mathrm{Var}(W_t) = t$.

### What the code does

`trajectories(dt)` starts at $W_0 = 0$ and adds random steps until time reaches 1. It returns two lists: the time points and the path values.

The script calls it for each step size in `delta` and draws all three paths on one chart:

| `dt` | Number of steps |
|---|---|
| 0.05 | 20 |
| 0.01 | 100 |
| 0.002 | 500 |

### How to read the chart

A smaller `dt` shows more fine detail, so the line looks more jagged. The three lines are three separate random paths, not one path drawn at three resolutions, so they are not expected to lie on top of each other.

### What to change

- `delta`: the list of step sizes. Use values that divide 1 evenly, otherwise the path ends slightly after $t = 1$.
- `random.seed(123)`: change the number for different paths, or remove the line for new paths on every run.

---

## 2. `Barrier_Option_Pricing.py`

### Idea

The stock price follows geometric Brownian motion under the risk-neutral measure:

$$
S_t = S_0 \exp\left( \left( r - \tfrac{1}{2}\sigma^2 \right) t + \sigma W_t \right)
$$

Monte Carlo pricing has three steps:

1. Simulate many possible price paths.
2. Calculate the option payoff on each one.
3. Average the payoffs and discount the average back to today.

$$
\text{Price} \approx e^{-rT} \cdot \frac{1}{M} \sum_{m=1}^{M} \text{Payoff}_m
$$

### European and barrier options

A **European option** depends only on the final price $S_T$:

$$
\text{Call} = \max(S_T - K, 0), \qquad \text{Put} = \max(K - S_T, 0)
$$

A **barrier option** has the same payoff, but it also matters whether the price touched a level $B$ along the way:

- **Knock-in:** pays only if the barrier *was* touched.
- **Knock-out:** pays only if the barrier was *not* touched.

Example: a down-and-out call with $S_0 = 100$, $K = 80$, $B = 85$. If the stock dips to 84 and then recovers to 110, a normal call pays $110 - 80 = 30$. The barrier call pays 0, because it was cancelled at 85.

This is why the European option needs only one random number per simulation, while the barrier option needs the whole path.

### Functions

**`trajectories(r, x, sigma, T, option='european', N=500)`** simulates the stock price.

- `option='european'` returns one number, the final price $S_T$.
- `option='barrier'` returns `(t_grid, S)`, the time points and the full path with `N` steps.

**`european(K, T, r, sigma, x, type='call', M=10000)`** returns the price of a European call or put.

**`barrier(B, K, T, r, sigma, x, type='call', barrier='in', M=10000)`** returns the price of a barrier call or put. You do not state "up" or "down". The function works it out from the barrier's position:

| Barrier position | `barrier='in'` | `barrier='out'` |
|---|---|---|
| $B \ge S_0$ | Up-and-in | Up-and-out |
| $B < S_0$ | Down-and-in | Down-and-out |

### Parameters

| Name | Meaning | Value in the script |
|---|---|---|
| `x` | Stock price today, $S_0$ | 100 |
| `K` | Strike price | 80 (calls), 120 (puts) |
| `B` | Barrier level | 85 (down-and-out), 115 (up-and-in) |
| `T` | Time to maturity in years | 0.5 |
| `r` | Risk-free rate per year, continuously compounded | 0.02 |
| `sigma` | Volatility per year | 0.2 |
| `type` | `'call'` or `'put'` | |
| `barrier` | `'in'` or `'out'` | |
| `M` | Number of simulations | 10,000 |
| `N` | Time steps per path | 500 |

### Results

Output with seed 123 (Python 3.13):

```text
Price of European Call: 21.2950
Price of European Put: 19.5583
Price of Barrier Down-and-Out Call: 19.6559
Price of Barrier Up-and-In Put: 2.0377
```

Compared with exact formulas. These reference values were calculated separately and are not part of the script:

| Option | Script | Exact price | Typical random error (1 standard error) |
|---|---|---|---|
| European call, $K = 80$ | 21.2950 | 21.0562 | 0.14 |
| European put, $K = 120$ | 19.5583 | 19.6371 | 0.13 |
| Down-and-out call, $K = 80$, $B = 85$ | 19.6559 | 19.4653 | 0.15 |
| Up-and-in put, $K = 120$, $B = 115$ | 2.0377 | 2.2535 | 0.05 |

The European exact prices come from Black-Scholes. The barrier exact prices assume the barrier is watched at every instant.

### Why the up-and-in put is further off

Its gap of 0.22 is about four standard errors, too large to be bad luck. The cause is the time grid.

The script checks the barrier at only 500 points per path. If the price crosses 115 and comes back between two points, the script misses it. Missed touches have opposite effects:

- **Knock-in** options come out too cheap, because some paths that should have been activated were not.
- **Knock-out** options come out too expensive, because some paths that should have been cancelled were not.

These scripts are for study, not for real trading decisions.
