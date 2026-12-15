from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_871 import Solution

MAX_DISTANCE = 10**9
MAX_FUEL = 10**9 - 1
MAX_STATIONS = 500


def reference_stops(target: int, start_fuel: int, stations: list[list[int]]) -> int:
    # 按加油次数记录最大可达距离，不采用最大堆的贪心选择。
    reach = [start_fuel] + [-1] * len(stations)
    for index, (position, fuel) in enumerate(stations):
        for stops in range(index, -1, -1):
            if reach[stops] >= position:
                reach[stops + 1] = max(reach[stops + 1], reach[stops] + fuel)
    return next((stops for stops, distance in enumerate(reach) if distance >= target), -1)


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, int, list[list[int]]]:
    target = draw(st.integers(1, MAX_DISTANCE))
    start_fuel = draw(st.integers(1, MAX_DISTANCE))
    size = draw(st.integers(0, min(MAX_STATIONS, target - 1)))
    stations = []
    previous = 0
    for index in range(size):
        # 为剩余站点预留严格递增的位置，所有站点均位于目的地之前。
        position = draw(st.integers(previous + 1, target - (size - index)))
        fuel = draw(st.integers(1, MAX_FUEL))
        stations.append([position, fuel])
        previous = position
    return target, start_fuel, stations


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=(1, 1, []))
@example(case=(100, 1, [[10, 100]]))
@example(case=(100, 10, [[10, 60], [20, 30], [30, 30], [60, 40]]))
@example(case=(MAX_DISTANCE, 1, []))
@example(case=(MAX_DISTANCE, MAX_DISTANCE, []))
@example(case=(1, MAX_DISTANCE, []))
@example(case=(2, 1, [[1, 1]]))
@example(case=(3, 1, [[1, 1]]))
@example(case=(3, 1, [[1, 1], [2, 1]]))
@example(case=(3, 1, [[2, MAX_FUEL]]))
@example(case=(3, 2, [[1, 1], [2, 1]]))
@example(case=(100, 25, [[10, 10], [20, 80]]))
@example(case=(MAX_DISTANCE, 1, [[1, MAX_FUEL]]))
@example(case=(MAX_DISTANCE, MAX_DISTANCE - 1, [[MAX_DISTANCE - 1, 1]]))
@example(case=(MAX_DISTANCE, MAX_DISTANCE, [[MAX_DISTANCE - 1, MAX_FUEL]]))
@example(case=(501, 1, [[position, 1] for position in range(1, 501)]))
@example(case=(502, 1, [[position, MAX_FUEL] for position in range(2, 502)]))
@example(case=(MAX_DISTANCE, 1, [[position, MAX_FUEL] for position in range(1, 501)]))
def test_minimum_stops_match_distance_model(
    case: tuple[int, int, list[list[int]]],
) -> None:
    target, start_fuel, stations = case
    expected = reference_stops(target, start_fuel, stations)
    result = Solution().minRefuelStops(
        target, start_fuel, [station.copy() for station in stations]
    )
    assert result == expected
