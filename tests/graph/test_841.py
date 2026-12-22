from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.graph.problem_841 import Solution

MAX_ROOMS = 1000
MAX_KEYS = 3000


def reference(rooms: list[list[int]]) -> bool:
    reachable = {0}
    while True:
        expanded = reachable.copy()
        for room in reachable:
            expanded.update(rooms[room])
        if expanded == reachable:
            return len(reachable) == len(rooms)
        reachable = expanded


@st.composite
def room_sets(draw: st.DrawFn) -> list[list[int]]:
    count = draw(st.integers(2, MAX_ROOMS))
    remaining = draw(st.integers(1, min(MAX_KEYS, count * count)))
    rooms: list[list[int]] = []
    keys = st.integers(0, count - 1)
    for room in range(count):
        minimum = max(0, remaining - (count - room - 1) * count)
        degree = draw(st.integers(minimum, min(count, remaining)))
        rooms.append(draw(st.lists(keys, min_size=degree, max_size=degree, unique=True)))
        remaining -= degree
    return rooms


@settings(max_examples=100, derandomize=True)
@given(rooms=room_sets())
@example(rooms=[[1], [2], [3], []])
@example(rooms=[[1, 3], [3, 0, 1], [2], [0]])
@example(rooms=[[1], []])
@example(rooms=[[0], []])
@example(rooms=[[], [0]])
@example(rooms=[[0, 1], [0, 1]])
@example(rooms=[[1], [0]])
@example(rooms=[[1, 2], [3], [3], []])
@example(rooms=[[1], [0], [3], [2]])
@example(rooms=[[2], [], [1]])
@example(rooms=[[1, 2], [], []])
@example(rooms=[[i + 1] for i in range(MAX_ROOMS - 1)] + [[]])
@example(rooms=[[(i + 1) % MAX_ROOMS] for i in range(MAX_ROOMS)])
@example(rooms=[[i] for i in range(MAX_ROOMS)])
@example(rooms=[[MAX_ROOMS - 1]] + [[] for _ in range(MAX_ROOMS - 2)] + [[0]])
@example(rooms=[list(range(MAX_ROOMS))] + [[] for _ in range(MAX_ROOMS - 1)])
@example(rooms=[list(range(MAX_ROOMS)) for _ in range(3)] + [[] for _ in range(MAX_ROOMS - 3)])
@example(rooms=[[]] + [list(range(MAX_ROOMS)) for _ in range(3)] + [[] for _ in range(MAX_ROOMS - 4)])
def test_room_reachability_matches_closure(rooms: list[list[int]]) -> None:
    assert Solution().canVisitAllRooms(rooms) is reference(rooms)
