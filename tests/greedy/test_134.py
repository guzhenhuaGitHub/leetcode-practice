from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_134 import Solution

MAX_SIZE = 10**5
MAX_VALUE = 10**4


def reference_starts(gas: list[int], cost: list[int]) -> list[int]:
    prefix = [0]
    for index in range(len(gas)):
        prefix.append(prefix[-1] + gas[index] - cost[index])
    total = prefix[-1]
    if total < 0:
        return []
    suffix_min = prefix.copy()
    for index in range(len(gas) - 1, -1, -1):
        suffix_min[index] = min(suffix_min[index], suffix_min[index + 1])
    starts: list[int] = []
    left_min = 0
    for index in range(len(gas)):
        # 后缀和绕回前缀的最低油量，都不能低于起点的累计值。
        if (
            suffix_min[index + 1] >= prefix[index]
            and total + left_min >= prefix[index]
        ):
            starts.append(index)
        left_min = min(left_min, prefix[index + 1])
    return starts


@st.composite
def circuits(draw: st.DrawFn) -> tuple[list[int], list[int]]:
    values = st.integers(0, MAX_VALUE)
    raw_gas = draw(st.lists(values, min_size=1, max_size=MAX_SIZE))
    size = len(raw_gas)
    raw_cost = draw(st.lists(values, min_size=size, max_size=size))
    if size == 1:
        return raw_gas, raw_cost
    if draw(st.integers(0, 1)) == 0:
        if not any(raw_cost):
            raw_cost[0] = draw(st.integers(1, MAX_VALUE))
        budget = sum(raw_cost) - 1
        gas = []
        for value in raw_gas:
            allocated = min(value, budget)
            gas.append(allocated)
            budget -= allocated
        return gas, raw_cost

    surplus = draw(st.integers(0, MAX_VALUE - 1))
    first_gain = draw(st.integers(surplus + 1, MAX_VALUE))
    gas, cost = [], []
    tank = 0
    for index in range(size):
        if index == 0:
            delta = first_gain
        elif index == size - 1:
            delta = surplus - tank
        else:
            lower = max(-MAX_VALUE, surplus + 1 - tank)
            upper = min(MAX_VALUE, surplus + (size - index - 1) * MAX_VALUE - tank)
            delta = max(lower, min(upper, raw_gas[index] - raw_cost[index]))
        common = min(raw_gas[index], raw_cost[index], MAX_VALUE - abs(delta))
        gas.append(common + max(delta, 0))
        cost.append(common + max(-delta, 0))
        tank += delta
    # 所有中途油量都大于最终余量，其他起点会在绕回前耗尽汽油。
    offset = draw(st.integers(0, size - 1))
    return gas[offset:] + gas[:offset], cost[offset:] + cost[:offset]


@settings(max_examples=100, derandomize=True)
@given(case=circuits())
@example(case=([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]))
@example(case=([2, 3, 4], [3, 4, 3]))
@example(case=([0], [0]))
@example(case=([0], [MAX_VALUE]))
@example(case=([MAX_VALUE], [0]))
@example(case=([MAX_VALUE], [MAX_VALUE]))
@example(case=([MAX_VALUE, 0], [0, MAX_VALUE]))
@example(case=([0, MAX_VALUE], [MAX_VALUE, 0]))
@example(case=([2, 0, 0], [0, 1, 1]))
@example(case=([0, 0, 2], [1, 1, 0]))
@example(case=([0] * MAX_SIZE, [MAX_VALUE] * MAX_SIZE))
@example(case=([MAX_VALUE] * (MAX_SIZE - 1) + [MAX_VALUE - 1], [MAX_VALUE] * MAX_SIZE))
@example(
    case=(
        [MAX_VALUE] + [MAX_VALUE - 1] * (MAX_SIZE - 1),
        [MAX_VALUE - 1] * (MAX_SIZE - 1) + [MAX_VALUE],
    )
)
@example(
    case=(
        [0] * (MAX_SIZE - 1) + [MAX_VALUE],
        [0] * (MAX_SIZE - 2) + [MAX_VALUE, 0],
    )
)
def test_start_matches_prefix_model(case: tuple[list[int], list[int]]) -> None:
    gas, cost = case
    starts = reference_starts(gas, cost)
    expected = starts[0] if starts else -1
    assert Solution().canCompleteCircuit(gas.copy(), cost.copy()) == expected
