from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.segment_tree.problem_732 import MyCalendarThree

LIMIT = 10**9
Booking = tuple[int, int]


@st.composite
def bookings(draw: st.DrawFn) -> list[Booking]:
    endpoints = sorted(
        draw(st.lists(st.integers(0, LIMIT), min_size=2, max_size=30, unique=True))
    )
    result: list[Booking] = []
    for _ in range(draw(st.integers(0, 400))):
        if draw(st.booleans()):
            first = draw(st.integers(0, len(endpoints) - 2))
            last = draw(st.integers(first + 1, len(endpoints) - 1))
            start, end = endpoints[first], endpoints[last]
        else:
            start = draw(st.integers(0, LIMIT - 1))
            end = draw(st.integers(start + 1, LIMIT))
        result.append((start, end))
    return result


def reference_maximum(events: dict[int, int]) -> int:
    active = maximum = 0
    for time in sorted(events):
        active += events[time]
        maximum = max(maximum, active)
    return maximum


@settings(max_examples=100, derandomize=True, deadline=None)
@given(schedule=bookings())
@example(schedule=[])
@example(schedule=[(0, 1)])
@example(schedule=[(LIMIT - 1, LIMIT)])
@example(schedule=[(0, LIMIT)])
@example(schedule=[(10, 20), (50, 60), (10, 40), (5, 15), (5, 10), (25, 55)])
@example(schedule=[(0, 1), (1, 2), (2, 3)])
@example(schedule=[(0, LIMIT)] * 400)
@example(schedule=[(i, i + 1) for i in range(400)])
@example(schedule=[(i, LIMIT - i) for i in range(400)])
@example(schedule=[(0, 10), (0, 5), (5, 10), (20, 30), (20, 30)])
def test_book_matches_sweep_reference(schedule: list[Booking]) -> None:
    calendar = MyCalendarThree()
    independent = MyCalendarThree()
    events: dict[int, int] = {}
    for start, end in schedule:
        events[start] = events.get(start, 0) + 1
        events[end] = events.get(end, 0) - 1
        assert calendar.book(start, end) == reference_maximum(events)
    # 新实例不继承另一个日历的预订。
    assert independent.book(0, LIMIT) == 1
