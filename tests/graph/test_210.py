from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_210 import Solution

MAX_COURSES = 2000


def is_acyclic(n: int, prerequisites: list[list[int]]) -> bool:
    outgoing: list[list[int]] = [[] for _ in range(n)]
    for course, prerequisite in prerequisites:
        outgoing[prerequisite].append(course)
    states = [0] * n
    for start in range(n):
        if states[start]:
            continue
        states[start] = 1
        stack = [(start, 0)]
        while stack:
            node, index = stack[-1]
            if index == len(outgoing[node]):
                states[node] = 2
                stack.pop()
                continue
            neighbor = outgoing[node][index]
            stack[-1] = (node, index + 1)
            if states[neighbor] == 1:
                return False
            if states[neighbor] == 0:
                states[neighbor] = 1
                stack.append((neighbor, 0))
    return True


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[list[int]]]:
    n = draw(st.integers(1, MAX_COURSES))
    if n == 1:
        return n, []
    limit = n * (n - 1)
    encoded = memoryview(draw(st.binary(min_size=0, max_size=4 * limit)))
    edges: set[tuple[int, int]] = set()
    for offset in range(0, len(encoded) - 3, 4):
        rank = int.from_bytes(encoded[offset:offset + 4], "little") % limit
        course, prerequisite = divmod(rank, n - 1)
        if prerequisite >= course:
            prerequisite += 1
        edges.add((course, prerequisite))
    return n, [[course, prerequisite] for course, prerequisite in sorted(edges)]


# 最大合法输入近四百万条边，不用固定的逐例时限限制业务契约。
@settings(max_examples=100, derandomize=True, deadline=None)
@given(case=cases())
@example(case=(2, [[1, 0]]))
@example(case=(4, [[1, 0], [2, 0], [3, 1], [3, 2]]))
@example(case=(1, []))
@example(case=(2, [[0, 1], [1, 0]]))
@example(case=(4, [[1, 0], [3, 2]]))
@example(case=(4, [[1, 0], [2, 1], [0, 2]]))
@example(case=(4, [[3, 0], [3, 1], [3, 2]]))
@example(case=(MAX_COURSES, []))
@example(case=(MAX_COURSES, [[node, node - 1] for node in range(1, MAX_COURSES)]))
@example(case=(MAX_COURSES, [[node, (node + 1) % MAX_COURSES]
                           for node in range(MAX_COURSES)]))
@example(case=(MAX_COURSES, [[course, prerequisite] for course in range(MAX_COURSES)
                           for prerequisite in range(MAX_COURSES) if course != prerequisite]))
def test_course_order_respects_every_prerequisite(case: tuple[int, list[list[int]]]) -> None:
    n, prerequisites = case
    possible = is_acyclic(n, prerequisites)
    result = Solution().findOrder(n, prerequisites)
    if not possible:
        assert result == []
        return
    assert sorted(result) == list(range(n))
    positions = {course: index for index, course in enumerate(result)}
    assert all(positions[prerequisite] < positions[course]
               for course, prerequisite in prerequisites)
