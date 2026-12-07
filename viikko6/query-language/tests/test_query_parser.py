import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from query_parser import parse


class TestQueryParser(unittest.TestCase):
    def test_parses_team_and_numeric_conditions(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertTrue(
            matcher.test(SimpleNamespace(team="NYR", goals=10))
        )
        self.assertTrue(
            matcher.test(SimpleNamespace(team="NYR", goals=19))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="NYR", goals=20))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="BOS", goals=15))
        )

    def test_and_has_higher_precedence_than_or(self):
        matcher = parse("team = NYR or team = BOS and goals >= 10")

        self.assertTrue(
            matcher.test(SimpleNamespace(team="NYR", goals=0))
        )
        self.assertTrue(
            matcher.test(SimpleNamespace(team="BOS", goals=10))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="BOS", goals=9))
        )

    def test_parentheses_override_operator_precedence(self):
        matcher = parse("(team = NYR or team = BOS) and goals >= 10")

        self.assertTrue(
            matcher.test(SimpleNamespace(team="NYR", goals=10))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="NYR", goals=9))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="EDM", goals=20))
        )

    def test_not_negates_an_individual_condition(self):
        matcher = parse("not goals >= 10 and team = NYR")

        self.assertTrue(
            matcher.test(SimpleNamespace(team="NYR", goals=9))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="NYR", goals=10))
        )
        self.assertFalse(
            matcher.test(SimpleNamespace(team="BOS", goals=9))
        )

    def test_not_negates_a_parenthesized_expression(self):
        matcher = parse("not (team = NYR and goals >= 10)")

        self.assertFalse(
            matcher.test(SimpleNamespace(team="NYR", goals=10))
        )
        self.assertTrue(
            matcher.test(SimpleNamespace(team="NYR", goals=9))
        )
        self.assertTrue(
            matcher.test(SimpleNamespace(team="BOS", goals=10))
        )

    def test_parses_first_assignment_example(self):
        players = [
            SimpleNamespace(name="Alexis Lafrenière", team="NYR", goals=17),
            SimpleNamespace(name="Jonny Brodzinski", team="NYR", goals=12),
            SimpleNamespace(name="Adam Fox", team="NYR", goals=10),
            SimpleNamespace(name="Too many goals", team="NYR", goals=20),
            SimpleNamespace(name="Other team", team="BOS", goals=17),
        ]
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertEqual(
            [player.name for player in players if matcher.test(player)],
            ["Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox"],
        )

    def test_parses_second_assignment_example(self):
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
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertEqual(
            [player.name for player in players if matcher.test(player)],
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

    def test_invalid_queries_raise_value_error(self):
        invalid_queries = [
            "",
            "team =",
            "goals > 10",
            "points = 20",
            "goals >=",
            "team = NYR and",
            "(team = NYR",
            "team = NYR)",
            "goals >= 10,",
        ]

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)

        with self.assertRaises(ValueError):
            parse(None)


if __name__ == "__main__":
    unittest.main()
