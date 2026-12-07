import re

from matchers import And, Not
from query_builder import QueryBuilder


_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_NUMBER = re.compile(r"\d+\Z")
_KEYWORDS = {"and", "not", "or"}


def _tokenize(query):
    tokens = []
    position = 0

    while position < len(query):
        if query[position].isspace():
            position += 1
            continue

        match = re.match(
            r">=|[<>=()]|[A-Za-z_][A-Za-z0-9_]*|\d+",
            query[position:],
        )
        if match is None:
            raise ValueError(f"Invalid query syntax at position {position}")

        tokens.append(match.group())
        position += len(match.group())

    return tokens


class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._position = 0

    def parse(self):
        if not self._tokens:
            raise ValueError("Query cannot be empty")

        matcher = self._parse_expression()
        if self._position != len(self._tokens):
            raise ValueError(f"Unexpected token: {self._current()}")

        return matcher

    def _parse_expression(self):
        query = self._parse_conjunction()

        while self._accept("or"):
            right = self._parse_conjunction()
            query = QueryBuilder().one_of(query, right)

        return query

    def _parse_conjunction(self):
        query = self._parse_unary()

        while self._accept("and"):
            right = self._parse_unary()
            query = QueryBuilder(
                (And(query.build(), right.build()),)
            )

        return query

    def _parse_unary(self):
        if self._accept("not"):
            query = self._parse_unary()
            return QueryBuilder((Not(query.build()),))

        return self._parse_primary()

    def _parse_primary(self):
        if self._accept("("):
            query = self._parse_expression()
            self._expect(")")
            return query

        return self._parse_condition()

    def _parse_condition(self):
        attribute = self._current()
        if not self._is_identifier(attribute) or attribute in _KEYWORDS:
            raise ValueError(f"Expected an attribute, got: {attribute}")
        self._advance()

        operator = self._current()
        if operator == "=":
            if attribute != "team":
                raise ValueError("Only team can be compared with '='")

            self._advance()
            team = self._current()
            if not self._is_identifier(team) or team in _KEYWORDS:
                raise ValueError(f"Expected a team name, got: {team}")
            self._advance()
            return QueryBuilder().plays_in(team)

        if operator in (">=", "<"):
            self._advance()
            value = self._current()
            if not _NUMBER.fullmatch(value):
                raise ValueError(f"Expected a number, got: {value}")

            self._advance()
            if operator == ">=":
                return QueryBuilder().has_at_least(int(value), attribute)
            return QueryBuilder().has_fewer_than(int(value), attribute)

        raise ValueError(f"Expected an operator after {attribute}")

    def _accept(self, token):
        if self._current() != token:
            return False

        self._advance()
        return True

    def _expect(self, token):
        if not self._accept(token):
            raise ValueError(f"Expected '{token}', got: {self._current()}")

    def _current(self):
        if self._position >= len(self._tokens):
            return "end of query"
        return self._tokens[self._position]

    def _advance(self):
        self._position += 1

    @staticmethod
    def _is_identifier(token):
        return bool(_IDENTIFIER.fullmatch(token))


def parse(query):
    if not isinstance(query, str):
        raise ValueError("Query must be a string")

    return _Parser(_tokenize(query)).parse().build()
