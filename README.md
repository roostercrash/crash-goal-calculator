# Crash goal calculator

**"I have 1,000 coins and I want 1,200. What is my chance?"** This calculator gives the exact answer for crash games: the chance to reach a balance goal within a number of rounds, betting the same amount at a fixed cash-out multiplier. No simulation, no dependencies, Python 3.8+.

```
$ python crash_goal.py --have 1000 --want 1200 --rounds 100 --bet 50 --target 2
Chance to reach 1200:       60.53%
What you win if you make it: +200.00
Rounds played on average:    53.8
If you miss, left on average: 488.75
Limit for any plan:          83.3% (balance / goal)
```

There is a browser version with no install: [crash goal calculator on RoosterCrash](https://roostercrash.com/en/crash-simulator/).

## Chance to grow 1,000 coins

At most 100 rounds, cashing out at 2x every time. The last two columns are one bet of the whole balance, and the ceiling no plan can pass.

| Goal | Win | Bets of 10 | Bets of 50 | Bets of 200 | One bet of 1,000 | Ceiling |
|---|---|---|---|---|---|---|
| 1,100 | +100 | 23.13% | 78.81% | 80.74% | 88.18% at 1.1x | 90.9% |
| 1,200 | +200 | 2.44% | 60.53% | 80.74% | 80.83% at 1.2x | 83.3% |
| 1,500 | +500 | 0.00% | 23.13% | 56.77% | 64.67% at 1.5x | 66.7% |
| 2,000 | +1,000 | 0.00% | 2.44% | 42.20% | 48.50% at 2x | 50.0% |
| 3,000 | +2,000 | 0.00% | 0.00% | 19.83% | 32.33% at 3x | 33.3% |

## What the numbers show

- **Small goals are reached often.** Growing 1,000 to 1,100 works out in about 8 of 10 tries with bets of 50 or 200.
- **Small bets need time.** With 100 rounds and bets of 10, +200 is almost out of reach (2.44%).
- **Bigger bets raise the chance and the price of a miss.** Bets of 200 reach 1,200 in 80.74% of tries and leave nothing otherwise. Bets of 50 reach it in 60.53% and leave 489 on average.
- **There is a hard ceiling: balance divided by goal.** With an RTP of 100% or less, the average balance never grows, so no staking plan can pass 50% for doubling your money.

## Compare plans

`--compare` tries about 80 same-bet plans and lists the ten with the best chance:

```
$ python crash_goal.py --have 1000 --want 1200 --rounds 100 --compare
```

From Python:

```python
from crash_goal import goal_chance

r = goal_chance(have=1000, want=1500, bet=100, target=3, rounds=25)
print(r["chance"], r["average_left_if_missed"])
```

Use `--rtp 0.99` (or any other value) for a game with a different return.

## The table

`data/crash-goal-odds.csv` has 380 plans that start with 1,000 coins: five goals, bets from 10 to 200, targets from 1.5x to 10x, and 25, 100 or 500 rounds, plus one bet of the whole balance for each goal.

| Column | Meaning |
|---|---|
| `start_balance`, `goal`, `profit_if_reached` | Coins at the start, coins wanted, and the difference |
| `max_rounds`, `bet`, `cash_out_target` | The plan |
| `chance_to_reach_goal_pct` | Exact chance to reach the goal, in % |
| `limit_for_any_plan_pct` | Balance / goal, in % |
| `average_rounds_played` | Rounds until the player stops, on average |
| `average_left_if_missed` | Average balance of the tries that miss the goal |
| `out_of_money_pct` | Chance that the balance no longer covers the bet, in % |

`python make_table.py` rebuilds it and `python make_table.py --check` compares it with the model.

## Method

1. The chance that a round reaches multiplier *m* is `RTP / m`, 97% / *m* by default. That is a common crash-game model and the one our own free simulator uses. A real game can differ, so check its RTP.
2. The program follows the chance of every possible number of wins after each round. The player stops at the goal, after the last round, or when the balance no longer covers the bet.
3. Money is counted in whole units, so nothing is lost to rounding.
4. `python -m unittest` checks the result against the published table, against 40,000 randomly played sessions per plan, and against the 3% average cost of the money bet.

## Limits

- Same bet and same target every round. Doubling after a loss is not covered here. The [strategy tester](https://roostercrash.com/en/crash-simulator/#strategy-tester) on the site has it.
- These are chances over many tries. They do not predict any round, and no plan turns the average in your favour.

## Related

- [Chicken Road payout tables and odds model](https://github.com/roostercrash/chicken-road-payout-odds): the same kind of maths for Chicken Road, with every step
- [Chicken Road odds calculator](https://roostercrash.com/en/chicken-road-calculator/)

## About, license and citation

Made by [RoosterCrash](https://roostercrash.com/en/about/), a site about crash-game maths. Some of its pages carry casino affiliate links. Code: MIT. Table and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). To cite it, see `CITATION.cff`.

Found an error? Open an issue or write to info@roostercrash.com.

*For information only. Gambling involves risk of loss; 18+.*
