"""python -m unittest"""
import random
import unittest

from crash_goal import ceiling, compare, goal_chance, one_bet_target


def played(have, want, bet, target, rounds, players, seed):
    """The same rules played out with random rounds, as an independent check."""
    rnd, hits = random.Random(seed), 0
    for _ in range(players):
        balance = have
        for _ in range(rounds):
            if balance >= want or balance < bet:
                break
            crash = int(97 / (1 - rnd.random())) / 100
            balance += bet * target - bet if crash >= target else -bet
        hits += balance >= want - 1e-9
    return hits / players


class GoalChance(unittest.TestCase):
    def test_table_on_roostercrash(self):
        published = {(1100, 10): 23.13, (1100, 50): 78.81, (1100, 200): 80.74, (1200, 10): 2.44, (1200, 50): 60.53,
                     (1200, 200): 80.74, (1500, 50): 23.13, (1500, 200): 56.77, (2000, 200): 42.20, (3000, 200): 19.83}
        for (goal, bet), pct in published.items():
            self.assertAlmostEqual(goal_chance(1000, goal, bet, 2, 100)["chance"] * 100, pct, delta=0.006)

    def test_one_bet(self):
        self.assertEqual(str(one_bet_target(1000, 1200)), "1.20")
        self.assertAlmostEqual(goal_chance(1000, 1200, 1000, "1.2", 1)["chance"], 0.97 / 1.2)

    def test_against_random_play(self):
        for i, (want, bet, target, rounds) in enumerate([(1200, 50, 2, 100), (1500, 100, 3, 25), (2000, 100, 5, 100), (1100, 20, 1.5, 100)]):
            exact, n = goal_chance(1000, want, bet, target, rounds)["chance"], 40000
            error = (exact * (1 - exact) / n) ** 0.5
            self.assertLess(abs(played(1000, want, bet, target, rounds, n, i) - exact), 4 * error)

    def test_limit(self):
        for want in (1100, 1500, 3000):
            for chance, *_ in compare(1000, want, 50):
                self.assertLess(chance, ceiling(1000, want))

    def test_average_money(self):
        """Whatever is won or lost must equal 3% of the money bet."""
        r = goal_chance(1000, 1200, 200, 2, 100)          # lands exactly on 1200, so every end balance is known
        end = r["chance"] * 1200 + (1 - r["chance"]) * r["average_left_if_missed"]
        self.assertAlmostEqual(1000 - end, 0.03 * 200 * r["average_rounds"], places=6)

    def test_bad_input(self):
        for args in [(1000, 900, 10, 2, 10), (1000, 1200, 2000, 2, 10), (1000, 1200, 10, 1, 10), (1000, 1200, 10, 2, 0), (1000, 1200, "0.001", 2, 10)]:
            with self.assertRaises(ValueError):
                goal_chance(*args)


if __name__ == "__main__":
    unittest.main()
