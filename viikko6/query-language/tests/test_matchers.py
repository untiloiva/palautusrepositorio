import unittest
from types import SimpleNamespace

from src.matchers import (
    All,
    And,
    HasAtLeast,
    HasFewerThan,
    Not,
    Or,
    PlaysIn,
)


class TestMatchers(unittest.TestCase):
    def setUp(self):
        self.player = SimpleNamespace(team="PHI", goals=10)

    def test_all_matches_any_player(self):
        self.assertTrue(All().test(self.player))

    def test_all_matches_every_player_in_a_list(self):
        players = [
            self.player,
            SimpleNamespace(team="NYR", goals=1),
        ]

        self.assertEqual(
            [player for player in players if All().test(player)],
            players,
        )

    def test_not_inverts_matcher_result(self):
        self.assertFalse(Not(PlaysIn("PHI")).test(self.player))
        self.assertTrue(Not(PlaysIn("NYR")).test(self.player))

    def test_or_matches_when_at_least_one_matcher_matches(self):
        matcher = Or(PlaysIn("NYR"), HasAtLeast(10, "goals"))
        no_match = Or(PlaysIn("NYR"), HasAtLeast(11, "goals"))

        self.assertTrue(matcher.test(self.player))
        self.assertFalse(no_match.test(self.player))

    def test_has_fewer_than_is_the_negation_of_has_at_least(self):
        fewer_than_ten = HasFewerThan(10, "goals")
        at_least_ten = HasAtLeast(10, "goals")

        self.assertFalse(fewer_than_ten.test(self.player))
        self.assertTrue(at_least_ten.test(self.player))

        self.player.goals = 9
        self.assertTrue(fewer_than_ten.test(self.player))
        self.assertFalse(at_least_ten.test(self.player))

    def test_has_fewer_than_query_matches_negated_has_at_least_query(self):
        players = [
            SimpleNamespace(name="Gabe", team="NYR", goals=0),
            SimpleNamespace(name="Zac", team="NYR", goals=1),
            SimpleNamespace(name="Connor", team="NYR", goals=2),
            SimpleNamespace(name="Other", team="PHI", goals=0),
        ]
        negated_query = And(
            Not(HasAtLeast(2, "goals")),
            PlaysIn("NYR"),
        )
        fewer_than_query = And(
            HasFewerThan(2, "goals"),
            PlaysIn("NYR"),
        )

        negated_results = [
            player.name for player in players
            if negated_query.test(player)
        ]
        fewer_than_results = [
            player.name for player in players
            if fewer_than_query.test(player)
        ]

        self.assertEqual(negated_results, ["Gabe", "Zac"])
        self.assertEqual(fewer_than_results, negated_results)

    def test_or_can_be_nested_in_and(self):
        players = [
            SimpleNamespace(name="David", team="BOS", points=106),
            SimpleNamespace(name="Sam", team="FLA", points=81),
            SimpleNamespace(name="Nathan", team="COL", points=116),
            SimpleNamespace(name="Other team", team="NYR", points=100),
            SimpleNamespace(name="Too few points", team="BOS", points=69),
        ]
        matcher = And(
            HasAtLeast(70, "points"),
            Or(
                PlaysIn("COL"),
                PlaysIn("FLA"),
                PlaysIn("BOS"),
            ),
        )

        matched_names = [
            player.name for player in players if matcher.test(player)
        ]

        self.assertEqual(matched_names, ["David", "Sam", "Nathan"])


if __name__ == "__main__":
    unittest.main()
