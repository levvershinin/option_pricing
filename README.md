# StudySandbox

Four small Python scripts for learning Monte Carlo simulation in finance. The first draws random Brownian motion paths. The second turns such paths into stock prices and uses them to price European, barrier and Asian options. The third simulates a stock price whose volatility is itself random (the Heston model). The fourth prices European options under that model.

| File | What it does | Output |
|---|---|---|
| `BM_Simulation.py` | Simulates Brownian motion on $[0, 1]$ with three different step sizes | A chart with three paths |
| `Option_Pricing_Exotic.py` | Prices European, barrier and Asian options by Monte Carlo | Six prices in the console |
| `Heston_Model.py` | Simulates a stock price under the Heston model with two methods | A chart comparing the two methods |
| `Option_pricing_Heston.py` | Prices European options under the Heston model by Monte Carlo | Two prices in the console |

The simulations use only Python's standard library (`random`, `math`, `statistics`), with no NumPy, so every step is visible in the code.

## Setup

You need Python 3.6 or newer and `matplotlib`:

```bash
pip install matplotlib
```

`Option_Pricing_Exotic.py` needs it too, even though its chart is commented out. Only `Option_pricing_Heston.py` runs without it.

## How to run

```bash
python BM_Simulation.py
python Option_Pricing_Exotic.py
python Heston_Model.py
python Option_pricing_Heston.py
```

The first opens a chart window. The second prints six prices and takes roughly 15 seconds, because it simulates 40,000 full price paths. The third opens a chart window. The fourth prints two prices from 20,000 full paths and also takes roughly 15 seconds.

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

![Three simulated Brownian motion paths with step sizes 0.05, 0.01 and 0.002](images/brownian_motion.png)

A smaller `dt` shows more fine detail, so the line looks more jagged. The three lines are three separate random paths, not one path drawn at three resolutions, so they are not expected to lie on top of each other.

### What to change

- `delta`: the list of step sizes. Use values that divide 1 evenly, otherwise the path ends slightly after $t = 1$.
- `random.seed(123)`: change the number for different paths, or remove the line for new paths on every run.

---

## 2. `Option_Pricing_Exotic.py`

This file prices all three option types. European and barrier options are explained here, Asian options in section 3.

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
- `option='barrier'` or `option='asian'` returns `(t_grid, S)`, the time points and the full path with `N` steps. Both do exactly the same thing.

**`european(K, T, r, sigma, x, type='call', M=10000)`** returns the price of a European call or put.

**`barrier(B, K, T, r, sigma, x, type='call', barrier='in', M=10000)`** returns the price of a barrier call or put. You do not state "up" or "down". The function works it out from the barrier's position:

| Barrier position | `barrier='in'` | `barrier='out'` |
|---|---|---|
| $B \ge S_0$ | Up-and-in | Up-and-out |
| $B < S_0$ | Down-and-in | Down-and-out |

**`asian(T, r, sigma, x, type='call', strike='avg_price', K=0, M=10000)`** returns the price of an Asian call or put. See section 3.

### Parameters

| Name | Meaning | Value in the script |
|---|---|---|
| `x` | Stock price today, $S_0$ | 100 |
| `K` | Strike price | 80 (European and barrier calls), 120 (European and barrier puts), 100 (Asian call) |
| `B` | Barrier level | 85 (down-and-out), 115 (up-and-in) |
| `T` | Time to maturity in years | 0.5 |
| `r` | Risk-free rate per year, continuously compounded | 0.02 |
| `sigma` | Volatility per year | 0.2 |
| `type` | `'call'` or `'put'` | |
| `barrier` | `'in'` or `'out'` | |
| `strike` | `'avg_price'` or `'avg_strike'`, Asian options only | |
| `M` | Number of simulations | 10,000 |
| `N` | Time steps per path | 500 |

### Results

Output with seed 123 (Python 3.13):

```text
Price of European Call: 21.2950
Price of European Put: 19.5583
Price of Barrier Down-and-Out Call: 19.6559
Price of Barrier Up-and-In Put: 2.0377
Price of Asian Call (average price): 3.5414
Price of Asian Put (average strike): 3.0061
```

European and barrier prices compared with exact formulas. These reference values were calculated separately and are not part of the script:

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

---

## 3. Asian options in `Option_Pricing_Exotic.py`

### Idea

An **Asian option** depends on the average stock price over the option's life, not only on the final price. The script uses the arithmetic average of all points on the path, including today's price:

$$
A = \frac{1}{N+1} \sum_{i=0}^{N} S_{t_i}
$$

There are two versions, chosen with the `strike` argument:

| `strike` | What the average replaces | Call payoff | Put payoff |
|---|---|---|---|
| `'avg_price'` | The final price | $\max(A - K, 0)$ | $\max(K - A, 0)$ |
| `'avg_strike'` | The strike | $\max(S_T - A, 0)$ | $\max(A - S_T, 0)$ |

Example: the stock is observed at 90, 100, 110 and 120, so the average is 105. With $K = 100$, a European call pays $120 - 100 = 20$. The average-price call pays only $105 - 100 = 5$. The average-strike call pays $120 - 105 = 15$.

### Why the average-price option is cheaper

An average moves less than the final price, because high and low values partly cancel out. Less movement means a cheaper option. With $K = 100$ and the other inputs unchanged, a European call costs about 6.12 and the average-price call about 3.49.

### Function

**`asian(T, r, sigma, x, type='call', strike='avg_price', K=0, M=10000)`** returns the price of an Asian call or put.

- For `'avg_price'`, always pass `K`. The default of 0 is only a placeholder.
- For `'avg_strike'`, `K` is not used, so you can leave it out.
- The argument order differs from `european()` and `barrier()`: here `K` comes near the end.

The other parameters are the same as in section 2.

### Results

The two Asian prices from the output in section 2, compared with reference prices:

| Option | Script | Reference price | Typical random error (1 standard error) |
|---|---|---|---|
| Average-price call, $K = 100$ | 3.5414 | 3.486 | 0.05 |
| Average-strike put | 3.0061 | 3.000 | 0.04 |

An arithmetic average has no simple exact formula like Black-Scholes. The reference prices come from a separate, more precise simulation with 300,000 paths, which is not part of the script.

Both results are within about one standard error of the reference, so the differences are ordinary random noise. The time grid is not a problem here, unlike for barrier options: missing a short move between two points hardly changes an average of 501 prices.

---

## 4. `Heston_Model.py`

### Idea

In section 2 the volatility $\sigma$ is one fixed number. Real markets have calm and nervous periods. The Heston model captures this by making the variance $v_t$ random too:

$$
dS_t = r S_t\, dt + \sqrt{v_t}\, S_t\, dW_t^{(1)}
$$

$$
dv_t = \kappa (\theta - v_t)\, dt + \sigma_2 \sqrt{v_t}\, dW_t^{(2)}
$$

Variance is volatility squared, so $v_t = 0.09$ means a volatility of $\sqrt{0.09} = 30\%$ per year.

Two features make the model realistic:

- **Mean reversion.** The term $\kappa(\theta - v_t)$ pulls the variance back to its long-term level $\theta$. If $v_t$ is above $\theta$, the pull is down. If it is below, the pull is up.
- **Correlation.** The two Brownian motions have correlation $\rho$. With $\rho < 0$, volatility tends to rise when the price falls, as it usually does in stock markets.

### What the code does

There is no simple direct formula for the Heston price path, so the script splits time into small steps $\Delta t = T/N$ and updates price and variance one step at a time. It does this with two methods and compares them.

Both methods use the same random numbers. `bm_simulation` creates two independent ones, $Z^v$ and $Z^{\perp}$, and mixes them into a third that has correlation $\rho$ with $Z^v$:

$$
Z^S = \rho Z^v + \sqrt{1 - \rho^2}\, Z^{\perp}, \qquad Z^v, Z^{\perp} \sim \mathcal{N}(0, 1)
$$

Because the random numbers are shared, any gap between the two price paths comes from the method, not from luck.

In the formulas below, $v^+ = \max(v, 0)$.

### Method 1: Euler with partial truncation

The simplest approach. Every step uses the values from the start of the step:

$$
v_{i+1} = v_i + \kappa(\theta - v_i)\Delta t + \sigma_2 \sqrt{v_i^+ \Delta t}\, Z_i^v
$$

$$
S_{i+1} = S_i + r S_i \Delta t + S_i \sqrt{v_i^+ \Delta t}\, Z_i^S
$$

"Partial" means that negative variance is replaced by 0 only under the square root, not in the mean-reversion term.

### Method 2: full truncation and trapezoidal rule

Here negative variance is replaced by 0 in both places:

$$
v_{i+1} = v_i + \kappa(\theta - v_i^+)\Delta t + \sigma_2 \sqrt{v_i^+ \Delta t}\, Z_i^v
$$

The price step uses the average variance over the step, not only its starting value. This is the trapezoidal rule:

$$
\bar{v}_i = \frac{v_i^+ + v_{i+1}^+}{2}
$$

$$
S_{i+1} = S_i \exp\left( \left( r - \frac{\bar{v}_i}{2} \right)\Delta t + \frac{\rho}{\sigma_2}\left( v_{i+1}^+ - v_i^+ - \kappa(\theta - \bar{v}_i)\Delta t \right) + \sqrt{(1 - \rho^2)\, \bar{v}_i \Delta t}\, Z_i^{\perp} \right)
$$

The term with $\rho / \sigma_2$ is the part of the price move that comes from the variance move. The new variance is already known at this point, so the code takes this part directly from it. Only the independent part still needs its own random number, $Z^{\perp}$.

The exponential also guarantees that the price stays positive.

### Why `max(v, 0)` is needed

In the exact model the variance cannot be negative. Both methods move in jumps, so they can step slightly below zero, and the square root of a negative number would break the simulation. Mean reversion then pulls the variance back up.

With the inputs below, this happens on about 5% of paths. On all other paths both methods produce exactly the same variance, and only the price step differs.

### Functions

**`bm_simulation(rho, T, N=500)`** returns `(Z_s, Z_v, Z_indep)`, the three lists of random numbers.

**`trajectories_heston_parteuler(S_0, v_0, r, theta, kappa, sigma_2, Z_v, Z_s, T, N=500)`** runs method 1.

**`trajectories_heston_fulleuler(S_0, v_0, r, theta, kappa, rho, sigma_2, Z_v, Z_indep, T, N=500)`** runs method 2.

Both simulation functions return `(S, v, t_grid)`: the price path, the variance path and the time points. If you change `N`, pass the same value to all three functions.

### Parameters

| Name | Meaning | Value in the script |
|---|---|---|
| `S_0` | Stock price today | 100 |
| `v_0` | Variance today | 0.09 (volatility 30%) |
| `r` | Risk-free rate per year | 0.02 |
| `theta` | Long-term variance, $\theta$ | 0.09 (volatility 30%) |
| `kappa` | Speed of return to $\theta$ | 1 |
| `rho` | Correlation between price and variance moves | -0.6 |
| `sigma_2` | Volatility of variance ("vol of vol"). Method 2 divides by it, so it cannot be 0 | 0.4 |
| `T` | Length of the simulation in years | 1 |
| `N` | Time steps per path | 500 |

### How to read the chart

![Heston price path simulated with two methods, and the difference between them](images/heston_price_path.png)

**Top:** the same price path from both methods. The lines lie almost on top of each other. The dotted line marks the starting price of 100. With seed 123 the price falls to about 73 and ends near 135.

**Bottom:** method 2 minus method 1. On this path the gap never exceeds 0.22, which is about 0.2% of the price.

The bottom panel shows how far the methods are from each other, not which one is closer to the truth.

### Which method is more accurate

To answer that, both were compared with a much finer simulation (8,000 steps, 60,000 paths). This check was done separately and is not part of the script:

| Steps per path, `N` | Average error of the final price, method 1 | Method 2 |
|---|---|---|
| 20 | 2.57 | 2.42 |
| 100 | 1.12 | 1.06 |
| 500 | 0.49 | 0.47 |

Method 2 is slightly better, by about 5%. Using more steps helps far more than changing the method. A likely reason is that both methods simulate the variance in almost the same way and differ only in the price step.

---

## 5. `Option_pricing_Heston.py`

### Idea

This file combines the two previous ideas: the Monte Carlo pricing from section 2 and the Heston price paths from section 4. The payoff and the discounting stay the same. Only the way the stock price is simulated changes.

$$
\text{Call} \approx e^{-rT} \cdot \frac{1}{M} \sum_{m=1}^{M} \max\left( S_T^{(m)} - K, 0 \right), \qquad \text{Put} \approx e^{-rT} \cdot \frac{1}{M} \sum_{m=1}^{M} \max\left( K - S_T^{(m)}, 0 \right)
$$

In section 2 a European option needed only one random number per simulation, because $S_T$ had a direct formula. Under the Heston model there is no such simple formula, so the script simulates the full path of 500 steps even though only the final price is used.

### Functions

**`trajectories_heston_fulleuler(S_0, v_0, r, theta, kappa, rho, sigma_2, T, N=500)`** simulates one path with method 2 from section 4 (full truncation and trapezoidal rule). The formulas are the same, but here the function draws its own random numbers. It returns `(S, v, t_grid)`.

**`european(K, S_0, v_0, r, theta, kappa, rho, sigma_2, T, type='call', M=10000)`** returns the price of a European call or put. The name is the same as in section 2, but the arguments are different.

### Parameters

The Heston parameters have the same meaning and the same values as in section 4. The new ones are:

| Name | Meaning | Value in the script |
|---|---|---|
| `K` | Strike price | 100 (call), 80 (put) |
| `type` | `'call'` or `'put'` | |
| `M` | Number of simulations | 10,000 |

### Results

Output with seed 123 (Python 3.13):

```text
European Call Option price: 12.4974
European Put Option price: 3.3933
```

Compared with reference prices, which were calculated separately and are not part of the script:

| Option | Script | Exact Heston price | Typical random error (1 standard error) | Black-Scholes price with constant 30% volatility |
|---|---|---|---|---|
| Call, $K = 100$ | 12.4974 | 12.2513 | 0.17 | 12.8216 |
| Put, $K = 80$ | 3.3933 | 3.5969 | 0.09 | 3.1140 |

The exact Heston price comes from the model's semi-analytic formula, which needs one numerical integral instead of a simulation.

The call is 1.4 standard errors from the exact price and the put 2.3. The put is a fairly unlucky draw, not a mistake in the method: with 400,000 paths the same scheme gives 12.23 and 3.60. A larger `M` brings the script closer to these values.

### What random volatility changes

The last column uses the same 30% volatility, but keeps it constant. Compared with it, the exact Heston price of the put with strike 80 is higher, and that of the call with strike 100 is lower. With $\rho < 0$, volatility tends to rise when the price falls, so large drops are more likely and protection against them costs more.

---

These scripts are for study, not for real trading decisions.
