from string import ascii_letters, digits

from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.union_find.problem_721 import Solution

MAX_ACCOUNTS = 1000


def reference(accounts: list[list[str]]) -> list[list[str]]:
    graph: list[list[int]] = [[] for _ in accounts]
    owners: dict[str, int] = {}
    for index, account in enumerate(accounts):
        for email in account[1:]:
            if email in owners:
                previous = owners[email]
                graph[index].append(previous)
                graph[previous].append(index)
            else:
                owners[email] = index
    visited: set[int] = set()
    result = []
    for index in range(len(accounts)):
        if index in visited:
            continue
        visited.add(index)
        pending = [index]
        emails: set[str] = set()
        while pending:
            node = pending.pop()
            emails.update(accounts[node][1:])
            for neighbor in graph[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    pending.append(neighbor)
        result.append([accounts[index][0], *sorted(emails)])
    return sorted(result)


@st.composite
def cases(draw: st.DrawFn) -> list[list[str]]:
    groups = draw(st.lists(st.integers(0, MAX_ACCOUNTS - 1), min_size=1, max_size=MAX_ACCOUNTS))
    names = {group: draw(st.text(ascii_letters, min_size=1, max_size=30)) for group in sorted(set(groups))}
    accounts = []
    for group in groups:
        prefix = f"g{group}_"
        token = st.text(ascii_letters + digits, min_size=0, max_size=26 - len(prefix))
        tokens = draw(st.lists(token, min_size=1, max_size=9))
        accounts.append([names[group], *[prefix + value + '@b.c' for value in tokens]])
    return accounts


@settings(max_examples=100, derandomize=True)
@given(accounts=cases())
@example(accounts=[["John", "johnsmith@mail.com", "john00@mail.com"], ["John", "johnnybravo@mail.com"], ["John", "johnsmith@mail.com", "john_newyork@mail.com"], ["Mary", "mary@mail.com"]])
@example(accounts=[["Gabe", "Gabe0@m.co", "Gabe3@m.co", "Gabe1@m.co"], ["Kevin", "Kevin3@m.co", "Kevin5@m.co", "Kevin0@m.co"], ["Ethan", "Ethan5@m.co", "Ethan4@m.co", "Ethan0@m.co"], ["Hanzo", "Hanzo3@m.co", "Hanzo1@m.co", "Hanzo0@m.co"], ["Fern", "Fern5@m.co", "Fern1@m.co", "Fern0@m.co"]])
@example(accounts=[["A", "a@b.c"]])
@example(accounts=[["Z" * 30, "z" * 26 + "@b.c"]])
@example(accounts=[["A", "a@b.c", "a@b.c"]])
@example(accounts=[["A", "a@b.c"], ["A", "b@b.c"]])
@example(accounts=[["A", "a@b.c", "b@b.c"], ["A", "c@b.c", "d@b.c"], ["A", "b@b.c", "c@b.c"]])
@example(accounts=[["A", "z@b.c", "A@b.c", "a@b.c"]])
@example(accounts=[["A", "a@b.c"] for _ in range(MAX_ACCOUNTS)])
@example(accounts=[["A", f"a{index}@b.c"] for index in range(MAX_ACCOUNTS)])
@example(accounts=[["A" * 30, *[f"a{index}_{email}@b.c" for email in range(9)]] for index in range(MAX_ACCOUNTS)])
@example(accounts=[["A", f"a{index}@b.c", f"a{index + 1}@b.c"] for index in range(MAX_ACCOUNTS)])
def test_merged_accounts_match_connected_components(accounts: list[list[str]]) -> None:
    result = Solution().accountsMerge([account.copy() for account in accounts])
    assert sorted(result) == reference(accounts)
