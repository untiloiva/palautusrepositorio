import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from query_builder import QueryBuilder


class TestQueryBuilder(unittest.TestCase):
    def test_empty_query_matches_every_player(self):
        matcher = QueryBuilder().build()

        self.assertTrue(matcher.test(SimpleNamespace(team="NYR", goals=0)))
        self.assertTrue(matcher.test(SimpleNamespace(team="BOS", goals=20)))

    def test_can_filter_by_team(self):
        matcher = QueryBuilder().plays_in("NYR").build()

        self.assertTrue(matcher.test(SimpleNamespace(team="NYR")))
        self.assertFalse(matcher.test(SimpleNamespace(team="BOS")))

    def test_chained_conditions_all_have_to_match(self):
        matcher = (
            QueryBuilder()
            .plays_in("NYR")
            .has_at_least(10, "goals")
            .has_fewer_than(20, "goals")
            .build()
        )

        self.assertTrue(matcher.test(SimpleNamespace(team="NYR", goals=10)))
        self.assertTrue(matcher.test(SimpleNamespace(team="NYR", goals=19)))
        self.assertFalse(matcher.test(SimpleNamespace(team="NYR", goals=9)))
        self.assertFalse(matcher.test(SimpleNamespace(team="NYR", goals=20)))
        self.assertFalse(matcher.test(SimpleNamespace(team="BOS", goals=15)))

    def test_one_of_combines_independent_query_branches(self):
        query = QueryBuilder()
        matcher = (
            query
            .one_of(
                query
                .plays_in("PHI")
                .has_at_least(10, "assists")
                .has_fewer_than(10, "goals"),
                query
                .plays_in("EDM")
                .has_at_least(50, "points"),
            )
            .build()
        )
        players = [
            SimpleNamespace(name="Egor", team="PHI", goals=3,
                            assists=12, points=15),
            SimpleNamespace(name="Connor", team="EDM", goals=26,
                            assists=74, points=100),
            SimpleNamespace(name="Evan", team="EDM", goals=14,
                            assists=53, points=67),
            SimpleNamespace(name="Rasmus", team="PHI", goals=4,
                            assists=15, points=19),
            SimpleNamespace(name="Nick", team="PHI", goals=3,
                            assists=17, points=20),
            SimpleNamespace(name="Leon", team="EDM", goals=52,
                            assists=54, points=106),
            SimpleNamespace(name="Cam", team="PHI", goals=4,
                            assists=13, points=17),
            SimpleNamespace(name="Jamie", team="PHI", goals=7,
                            assists=13, points=20),
            SimpleNamespace(name="Travis", team="PHI", goals=8,
                            assists=22, points=30),
            SimpleNamespace(name="Not matched", team="NYR", goals=0,
                            assists=0, points=0),
        ]

        matched_names = [
            player.name for player in players if matcher.test(player)
        ]

        self.assertEqual(
            matched_names,
            [
                "Egor",
                "Connor",
                "Evan",
                "Rasmus",
                "Nick",
                "Leon",
                "Cam",
                "Jamie",
                "Travis",
            ],
        )


if __name__ == "__main__":
    unittest.main()
