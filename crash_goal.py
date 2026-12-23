"""Exact chance to reach a balance goal in a crash game (no simulation, standard library only).

    python crash_goal.py --have 1000 --want 1200 --rounds 100 --bet 50 --target 2
    python crash_goal.py --have 1000 --want 1200 --rounds 100 --compare

The player makes the same bet every round with the same cash-out target and stops when the goal is reached,
when the rounds are over, or when the balance no longer covers the next bet.

Crash model: chance that a round reaches a multiplier m = RTP / m (0.97 / m by default).
"""
import argparse
from decimal import Decimal, InvalidOperation, ROUND_CEILING

UNIT = 10000                    # money is kept as whole numbers of 0.0001, so nothing is lost to rounding
BET_SHARES = ("0.01", "0.02", "0.05", "0.1", "0.2", "0.25", "0.5", "1")
TARGETS = ("1.1", "1.2", "1.5", "2", "3", "5", "10", "20", "50", "100")


def cents(value, name):
    """Decimal with at most two decimal places."""
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{name}: not a number") from None
    if not d.is_finite() or d != d.quantize(Decimal("0.01")):
        raise ValueError(f"{name}: use at most two decimal places")
    return d


def goal_chance(have, want, bet, target, rounds, rtp=0.97):
    """Returns a dict: chance (0-1), profit, average_rounds, average_left_if_missed, out_of_money (0-1)."""
    have, want = cents(have, "have"), cents(want, "want")
    bet, target = cents(bet, "bet"), cents(target, "target")
    if not want > have > 0:
        raise ValueError("the goal must be higher than the balance, and the balance above 0")
    if not 0 < bet <= have:
        raise ValueError("the bet must be above 0 and not higher than the balance")
    if target < Decimal("1.01"):
        raise ValueError("the cash-out target must be at least 1.01")
    if rounds < 1 or not 0 < rtp <= 1:
        raise ValueError("rounds must be at least 1, and rtp between 0 and 1")
    start, goal, stake, paid = (int(v * UNIT) for v in (have, want, bet, bet * target))
    win = rtp / float(target)
    alive = [1.0]               # alive[w] = chance of still playing with w wins so far
    hit = out = missed_money = average_rounds = 0.0
    for n in range(1, rounds + 1):
        average_rounds += sum(alive)
        after = [0.0] * (len(alive) + 1)
        for w, chance in enumerate(alive):
            if chance:
                after[w + 1] += chance * win
                after[w] += chance * (1 - win)
        for w, chance in enumerate(after):
            if not chance:
                continue
            balance = start - n * stake + w * paid
            if balance >= goal:
                hit += chance
            elif balance < stake:
                out += chance
                missed_money += chance * balance
            elif n == rounds:
                missed_money += chance * balance
            else:
                continue
            after[w] = 0.0
        alive = after
    missed = 1 - hit
    return {"chance": hit, "profit": float(want - have), "average_rounds": average_rounds,
            "average_left_if_missed": missed_money / missed / UNIT if missed > 1e-12 else 0.0, "out_of_money": out}


def one_bet_target(have, want):
    """Smallest two-decimal multiplier that turns the whole balance into the goal with one bet."""
    return (cents(want, "want") / cents(have, "have")).quantize(Decimal("0.01"), rounding=ROUND_CEILING)


def ceiling(have, want):
    """No way of betting can beat balance / goal: with RTP <= 100% the average balance never grows."""
    return float(cents(have, "have") / cents(want, "want"))


def compare(have, want, rounds, rtp=0.97):
    """Same-bet plans sorted from the highest chance to the lowest: (chance, bet, target, details)."""
    have = cents(have, "have")
    plans = {(have, one_bet_target(have, want))}
    for share in BET_SHARES:
        bet = (have * Decimal(share)).quantize(Decimal("0.01"))
        if bet > 0:
            plans.update((bet, Decimal(t)) for t in TARGETS)
    rows = []
    for bet, target in plans:
        r = goal_chance(have, want, bet, target, rounds, rtp)
        rows.append((r["chance"], bet, target, r))
    return sorted(rows, key=lambda r: (-r[0], r[1], r[2]))


def main():
    p = argparse.ArgumentParser(description="Exact chance to reach a balance goal in a crash game")
    p.add_argument("--have", default="1000", help="balance now (default 1000)")
    p.add_argument("--want", default="1200", help="balance you want (default 1200)")
    p.add_argument("--rounds", type=int, default=100, help="most rounds you will play (default 100)")
    p.add_argument("--bet", default="50", help="bet per round (default 50)")
    p.add_argument("--target", default="2", help="cash-out multiplier (default 2)")
    p.add_argument("--rtp", type=float, default=0.97, help="return to player, 0.97 = 97%% (default)")
    p.add_argument("--compare", action="store_true", help="list the ten same-bet plans with the best chance")
    a = p.parse_args()
    try:
        if a.compare:
            print(f"{a.have} -> {a.want} within {a.rounds} rounds, RTP {a.rtp:.1%}")
            print(f"{'bet':>10} {'cash out at':>12} {'chance':>8} {'avg rounds':>11} {'left if missed':>15}")
            for chance, bet, target, r in compare(a.have, a.want, a.rounds, a.rtp)[:10]:
                print(f"{bet:>10.2f} {str(target) + 'x':>12} {chance:>8.1%} {r['average_rounds']:>11.1f} {r['average_left_if_missed']:>15.2f}")
        else:
            r = goal_chance(a.have, a.want, a.bet, a.target, a.rounds, a.rtp)
            print(f"Chance to reach {a.want}:       {r['chance']:.2%}")
            print(f"What you win if you make it: +{r['profit']:.2f}")
            print(f"Rounds played on average:    {r['average_rounds']:.1f}")
            print(f"If you miss, left on average: {r['average_left_if_missed']:.2f}")
        print(f"Limit for any plan:          {ceiling(a.have, a.want):.1%} (balance / goal)")
    except (ValueError, ArithmeticError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
