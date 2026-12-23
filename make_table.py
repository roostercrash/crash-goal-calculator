"""Writes data/crash-goal-odds.csv.   python make_table.py --check   compares instead of writing."""
import sys
from decimal import Decimal
from pathlib import Path

from crash_goal import ceiling, goal_chance, one_bet_target

OUT = Path(__file__).resolve().parent / "data" / "crash-goal-odds.csv"
HAVE = 1000
GOALS = (1100, 1200, 1500, 2000, 3000)
BETS = (10, 20, 50, 100, 200)
TARGETS = ("1.5", "2", "3", "5", "10")
ROUNDS = (25, 100, 500)


def table():
    lines = ["start_balance,goal,profit_if_reached,max_rounds,bet,cash_out_target,chance_to_reach_goal_pct,"
             "limit_for_any_plan_pct,average_rounds_played,average_left_if_missed,out_of_money_pct"]
    for goal in GOALS:
        plans = [(1, HAVE, one_bet_target(HAVE, goal))] + [(n, b, Decimal(t)) for n in ROUNDS for b in BETS for t in TARGETS]
        for rounds, bet, target in plans:
            r = goal_chance(HAVE, goal, bet, target, rounds)
            lines.append(f"{HAVE},{goal},{goal - HAVE},{rounds},{bet},{target.normalize():f},{r['chance'] * 100:.2f},"
                         f"{ceiling(HAVE, goal) * 100:.2f},{r['average_rounds']:.1f},{r['average_left_if_missed']:.2f},{r['out_of_money'] * 100:.2f}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    text = table()
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8").replace("\r\n", "\n") == text
        print("table matches the model" if same else "table differs from the model")
        sys.exit(0 if same else 1)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="")
    print(f"wrote {OUT.name}: {text.count(chr(10)) - 1} rows")
