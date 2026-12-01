# Data Bazaar v0

I simulate one data sale where AI agents bargain for a consumer and a firm. The question is what happens when one side's agent is weaker or knows less: who ends up with the surplus, and how often the deal just falls apart.

It's just a simple model meant to see what could go wrong. It includes one consumer, one firm, fixed numbers, a simple price rule. It doesn't prove anything about real data markets, it's just there to make the argument concrete.

## Why this exists

The idea started with a 2011 story: two US malls tracked shoppers' phones to build heat maps of foot traffic, and one commenter under the Ars Technica article replied, "Pay me if you want data about me." Augusto Gonzalez-Bonorino's "Privacy Brokers" post imagines a fix: everyone gets an AI agent that negotiates over their data. My question was simpler. Does an agent actually help the person it works for?

v0 is my core hypothesis, written down before any further version. It bets on three things:

- Lost deals come from the agents' noise compared with the gap between the two true values.
- The split comes from β, which theory doesn't pin down for AI agents, so I report it across every value.
- The side with the weaker agent eats most of the loss.

Later versions (a matching model, representative agents, a β derived from something like patience) are technical changes, not new ideas. They'll change the numbers and who ends up with which agent, but the mechanism stays the same: noisy agents lose deals, and the weak side pays for it.

## The model

A consumer has a private **reservation price** $r = 4$ (the lowest price they would accept for their data). A firm has a private **value** $v = 10$ (the most it would pay). Each side has an AI agent of type *strong* or *weak*:

| agent type | $\sigma$ (noise in its report) | $b$ (bargaining strength) |
|---|---|---|
| strong | 0.5 | 2 |
| weak | 3.0 | 1 |

Each agent reports its principal's number with noise:

$$\hat r = r + \varepsilon_c, \qquad \hat v = v + \varepsilon_f, \qquad \varepsilon \sim N(0, \sigma^2)$$

The bazaar only sees $\hat r$, $\hat v$, $b_c$, $b_f$. From those it sets the consumer's share $\beta$ and the price:

```math
\beta = \frac{b_c}{b_c + b_f}, \qquad p = \begin{cases} \hat r + \beta(\hat v - \hat r) & \text{if } \hat r \le \hat v \\ \text{no deal} & \text{otherwise} \end{cases}
```

Outcomes are scored with the **true** $r$ and $v$:

$$CS = p - r, \qquad FS = v - p, \qquad CS + FS + \text{lost value} = v - r = 6$$

A **lost deal** is no deal even though $r \le v$ (lost value $= v - r$). A **bad sale** is a deal with $p < r$. A **bad buy** is a deal with $p > v$.

**Benchmark** (full information, equal power): $p^* = 7$, $CS = 3$, $FS = 3$, no lost deals.

## Assumptions

1. One consumer, one firm, one unit of data, sold whole or not at all.
2. Fixed true values $r = 4$ and $v = 10$. The exact numbers are ad hoc. What actually drives the results is the 6 dollar gap compared with the agents' noise.
3. Each agent reports its side's true value plus normal noise with mean zero, independent across agents. Strong agents have $\sigma = 0.5$, weak agents $\sigma = 3$. The noise shape is ad hoc too, but clipped and lognormal versions point the same way (see Robustness).
4. Agents report truthfully. They don't shade their guesses on purpose and have no beliefs about the other side, so there's no equilibrium to solve.
5. A deal happens if and only if $\hat r \le \hat v$.
6. Price $`p = (1 - \beta)\hat r + \beta\hat v`$, so it always lands between the two reports. It's a standard rule from the bargaining literature, but I assume it, I don't derive it.
7. $`\beta = b_c / (b_c + b_f)`$, with strong $b = 2$ and weak $b = 1$. The most ad hoc choice here. Theory ties bargaining shares to things like patience (Rubinstein 1982), but nothing tells me how an AI agent's strength maps onto $\beta$. Step B and the blog figures fix $\beta = 1/2$ instead.
8. One shot, meaning no renegotiation and walking away pays zero to both sides, so refusing costs nothing.
9. Risk neutral, so outcomes are judged by averages.

The lost-deal rate depends only on assumptions 2 and 3. The split between consumer and firm depends on 6 and 7, which is why I made beta_range.png (below), which shows the split for every $\beta$ from 0 to 1.

## Step A: bargaining only ($\sigma = 0$)

| consumer / firm agent | $\beta$ | $p$ | CS | FS |
|---|---|---|---|---|
| strong / strong | 1/2 | 7.00 | 3.00 | 3.00 |
| weak / strong | 1/3 | 6.00 | 2.00 | 4.00 |
| strong / weak | 2/3 | 8.00 | 4.00 | 2.00 |
| weak / weak | 1/2 | 7.00 | 3.00 | 3.00 |

## Step B: learning only ($\beta = 1/2$, 100,000 draws per scenario, seed 0)

Rates are shares of all draws. The formula column is $\Phi\left(-\frac{v - r}{\sqrt{\sigma_c^2 + \sigma_f^2}}\right)$.

| consumer / firm agent | lost deals | formula | bad sales | bad buys | mean CS | mean FS | mean total | std CS |
|---|---|---|---|---|---|---|---|---|
| strong / strong | 0.00% | 0.00% | 0.00% | 0.00% | 3.00 | 3.00 | 6.00 | 0.35 |
| weak / strong | 2.49% | 2.43% | 2.41% | 0.69% | 2.84 | 3.01 | 5.85 | 1.49 |
| strong / weak | 2.42% | 2.43% | 0.76% | 2.37% | 3.01 | 2.85 | 5.85 | 1.50 |
| weak / weak | 7.99% | 7.86% | 7.19% | 7.27% | 2.76 | 2.76 | 5.52 | 2.19 |

## Figures

![Outcome map](figures/outcome_map.png)
*2,000 weak/weak draws of the two reports, colored by outcome. The lines mark where deals fail or land at a bad price.*

![Surplus split](figures/surplus_split.png)
*Mean CS, FS and lost value per scenario. Every bar adds up to 6 dollars.*

![Consumer gain histogram](figures/consumer_gain_hist.png)
*Consumer surplus on completed deals with a strong firm agent. With normal noise, a weak consumer agent sells below its minimum in 2.47% of completed deals (2.41% of all draws), a strong one never does. That rate depends on the noise shape. With clipped or lognormal noise it's 0% here, since a bad sale would need a negative report (see Robustness).*

![Noise sweep](figures/noise_sweep.png)
*Lost deal rate as both agents get noisier, the simulation lines up with the formula very closely.*

## Writeup figures

![Who gets the 6 dollars](figures/blog/who_gets_the_6.png)
*Average outcome over 100,000 simulated sales per scenario. A lost deal counts as 0 dollars for both sides. The price is an even split between the two agents' guesses (β = ½) in every bar.*

![Beta range](figures/blog/beta_range.png)
*Your agent weak, the company's strong, across every possible split. The lost value doesn't depend on β, and the gap between the solid and dashed blue lines is what a weak agent costs you at each split.*

## Robustness

I wanted to check whether Step B only works because I picked normal noise, or because of how wide the deal zone is. Every case here is a weak consumer agent vs a strong firm agent ($\sigma_f = 0.5$), $\beta = 1/2$, $r = 4$, 100,000 draws, seed 0. The noise shape is applied to both agents' reports. Benchmark CS $= (v - r)/2$.

- **a) Noise shape** ($v = 10$, $\sigma_c = 3$). *Normal* is the baseline. *Clipped* is the normal report, floored at 0 dollars. *Lognormal* is $\text{true} \cdot e^{z}$, $z \sim N(-s^2/2, s^2)$, $s = \sqrt{\ln(1 + (\sigma/\text{true})^2)}$, which gives the same mean and the same dollar standard deviation as the normal report, but always positive and skewed right.
- **b) Grid** (normal noise): deal-zone width $`v - r \in \{2, 6, 10\}`$, so $`v \in \{6, 10, 14\}`$; $`\sigma_c \in \{1, 2, 3, 5\}`$.

| case | noise | $v - r$ | $\sigma_c$ | lost deals | bad sales | bad buys | mean CS | mean FS | benchmark CS |
|---|---|---|---|---|---|---|---|---|---|
| a | normal | 6 | 3 | 2.49% | 2.41% | 0.69% | 2.84 | 3.01 | 3.00 |
| a | clipped | 6 | 3 | 2.49% | 0.00% | 0.69% | 2.91 | 2.94 | 3.00 |
| a | lognormal | 6 | 3 | 4.54% | 0.00% | 0.57% | 2.65 | 3.07 | 3.00 |
| b | normal | 2 | 1 | 3.74% | 3.65% | 2.62% | 0.94 | 0.99 | 1.00 |
| b | normal | 2 | 2 | 16.73% | 16.49% | 4.74% | 0.61 | 1.06 | 1.00 |
| b | normal | 2 | 3 | 25.72% | 25.55% | 4.09% | 0.28 | 1.21 | 1.00 |
| b | normal | 2 | 5 | 34.63% | 34.56% | 2.91% | -0.25 | 1.56 | 1.00 |
| b | normal | 6 | 1 | 0.00% | 0.00% | 0.00% | 3.00 | 3.00 | 3.00 |
| b | normal | 6 | 2 | 0.21% | 0.19% | 0.11% | 2.99 | 3.00 | 3.00 |
| b | normal | 6 | 3 | 2.49% | 2.41% | 0.69% | 2.84 | 3.01 | 3.00 |
| b | normal | 6 | 5 | 11.67% | 11.56% | 1.49% | 2.17 | 3.13 | 3.00 |
| b | normal | 10 | 1 | 0.00% | 0.00% | 0.00% | 5.00 | 5.00 | 5.00 |
| b | normal | 10 | 2 | 0.00% | 0.00% | 0.00% | 5.00 | 5.00 | 5.00 |
| b | normal | 10 | 3 | 0.06% | 0.05% | 0.01% | 5.00 | 5.00 | 5.00 |
| b | normal | 10 | 5 | 2.39% | 2.33% | 0.42% | 4.74 | 5.02 | 5.00 |

How much the weak side loses depends on the noise relative to the deal zone, but the weak consumer never comes out ahead of the benchmark in any case. When the noise is small next to the zone and no deals get lost, the gap is basically zero (within simulation error). Once deals start getting lost, the weak consumer keeps less than the benchmark and less than the firm.

Clipping removes bad sales here but leaves lost deals where they were, and the consumer still ends up below 3 dollars. Lognormal noise also removes bad sales, but the right skew (big over-reports) nearly doubles lost deals, so the weak consumer actually does worse than with normal noise. (Sanity check: the width 6, $\sigma_c = 3$ cell matches the weak/strong row from Step B exactly.)

## What I learned

A weak agent creates this snowball effect. Not only does it get you a worse price, but loses deals that should have happened, and the person it works for ends up paying for it. I also learned to separate what the model actually pins down (how much value gets lost) from what it doesn't (how the rest gets split), which is why I show the split across every β instead of cherry-picking one. More in the essay: [A Seat at the Data Bazaar](writeup/a-seat-at-the-data-bazaar-v0.pdf).

## Next steps

- **v0.1:** combine the bargaining gap ($b$) and the noise gap ($\sigma$) in one run.
- **v1:** a matching model with representative agents, so $\beta$ comes out of the model instead of being assumed. Then rich and poor consumers, including cases where no deal is actually the right outcome, and the question the essay ends on: who ends up with which agent.

## How to run

```bash
pip install -r requirements.txt
python3 run_v0.py
python3 -m pytest
```

## Related work

- Chatterjee & Samuelson (1983), "Bargaining under Incomplete Information", *Operations Research* 31(5), 835–851. The price rule in assumption 6 is their k-double auction rule.
- Rubinstein (1982), "Perfect Equilibrium in a Bargaining Model", *Econometrica* 50(1), 97–109. Derives bargaining shares from patience.
- Tamer (2010), "Partial Identification in Econometrics", *Annual Review of Economics* 2, 167–195. Framing for reporting outcomes as a range instead of fixing $\beta$.
- Karten, Crow & Jin (2026), "Agent Bazaar: Enabling Economic Alignment in Multi-Agent Marketplaces", Princeton.
- Gonzalez-Bonorino (2026), "Cookie Smartphones" and "Privacy Brokers", *Augusto's Substack*.
- Gallagher (2011), "We're watching: Malls track shoppers' cell phone signals to gather marketing data", *Ars Technica*.
- Lanier & Weyl (2018), "A Blueprint for a Better Digital Society", *Harvard Business Review*.
- Roth (2007), "Repugnance as a Constraint on Markets", *Journal of Economic Perspectives* 21(3), 37–58, quoting Fox (2006).
- Acemoglu, Makhdoumi, Malekian & Ozdaglar (2022), "Too Much Data", *AEJ: Microeconomics* 14(4), 218–256.

Full references are in the essay.

Simulation code written with help from Claude Code, model design and writeup are my own.
