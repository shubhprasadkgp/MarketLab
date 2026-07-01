# ReinforCents Lite - RL Trader V1 Findings

## Project Overview

The goal of this phase was to introduce a Reinforcement Learning (Q-Learning) trader into the existing multi-agent stock market simulation and evaluate whether it could discover profitable trading behavior against rule-based agents.

The existing market consisted of:

- 4 Random Traders
- 2 Market Makers
- 2 Momentum Traders
- 2 Mean Reversion Traders

The RL trader was added as an additional market participant.

---

# RL Trader Design

## State Representation

1. Cash Ratio (Low / Medium / High)
2. Share Ratio (Low / Medium / High)
3. 1-Day Return (Negative / Neutral / Positive)
4. 5-Day Return (Negative / Neutral / Positive)

Total theoretical states:

3 × 3 × 3 × 3 = 81 states

## Action Space

- Hold
- Buy 1 Share
- Sell 1 Share

## Reward Function

Reward = Current Wealth - Previous Wealth

Where:

Wealth = Cash + Shares × Market Price

---

# Training Results

- Trained for 1000 episodes.
- Q-table consistently converged to ~75 visited states.
- Epsilon decayed successfully from 1.0 to 0.01.
- Learned policy was reproducible.

Example:

- Episode 0 → 21 states
- Episode 250 → 72 states
- Episode 950 → 75 states

---

# Evaluation Results

## Single RL Trader

Typical leaderboard:

RL1 ~33
MM1 ~30
MT2 ~29
MM2 ~27
MT1 ~26
MR1 ~18
MR2 ~13
Randoms ~6

## Two RL Traders

Typical leaderboard:

RL1 ~68
RL2 ~68
MT2 ~59
MT1 ~55
MM1 ~43
MM2 ~39
MR1 ~25
Randoms ~20

---

# Key Discovery

Visual inspection of many simulations showed that the RL trader was not actively trading throughout the simulation.

Observed behaviour:

1. Aggressively buy shares during the first few days.
2. Exhaust most available cash.
3. Accumulate large inventory.
4. Stop trading almost completely.
5. Hold inventory for the remainder of the simulation.

The RL agent effectively learned:

Buy Early → Hold Inventory → Profit

---

# Market Impact

Observed feedback loop:

RL buys aggressively
→ Price rises
→ Momentum traders detect trend
→ Momentum traders buy
→ Trend strengthens
→ RL profits from accumulated inventory

This suggests the RL trader exploits the behaviour of momentum traders.

---

# Why Everyone Became Profitable

Initially this looked suspicious because almost every trader showed positive returns.

However:

- Every trader begins with 5 shares.
- RL-induced upward drift increases portfolio values.
- Even weak traders benefit from mark-to-market gains.

Example:

Initial Price ≈ 100
Final Price ≈ 103.7

The market was drifting upward, but not exploding.

---

# Interpretation

The RL trader did not learn a sophisticated trading strategy.

Instead, it learned a simple but effective exploit:

Accumulate inventory before the market trend develops and then hold.

This is a classic example of reward-function exploitation:

The agent optimized exactly what it was rewarded for, rather than the intended notion of intelligent trading.

---

# Lessons Learned

## What Worked

- Q-Learning implementation
- State discretization
- Exploration / exploitation
- Model persistence
- Multi-agent interaction

## What Did Not Work

The reward function unintentionally encouraged:

- Inventory hoarding
- Passive holding
- Trend exploitation

instead of active trading.

---

# V2 Ideas

- Transaction costs
- Inventory penalties
- Risk-adjusted rewards
- Realized PnL rewards
- Richer state representation
- Multi-RL training environments

---

# Conclusion

The RL trader successfully learned a profitable policy.

However, the learned policy was:

Buy inventory early
→ Trigger momentum feedback
→ Hold inventory
→ Profit from appreciation

This became an important lesson about reward design and emergent behaviour in reinforcement learning systems.
