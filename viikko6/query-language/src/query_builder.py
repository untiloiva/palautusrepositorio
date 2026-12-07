from matchers import All, And, HasAtLeast, HasFewerThan, Or, PlaysIn


class QueryBuilder:
    def __init__(self, matchers=()):
        self._matchers = tuple(matchers)

    def _with_matcher(self, matcher):
        return QueryBuilder((*self._matchers, matcher))

    def plays_in(self, team):
        return self._with_matcher(PlaysIn(team))

    def has_at_least(self, value, attr):
        return self._with_matcher(HasAtLeast(value, attr))

    def has_fewer_than(self, value, attr):
        return self._with_matcher(HasFewerThan(value, attr))

    def one_of(self, *queries):
        return self._with_matcher(
            Or(*(query.build() for query in queries))
        )

    def build(self):
        if not self._matchers:
            return All()

        return And(*self._matchers)
