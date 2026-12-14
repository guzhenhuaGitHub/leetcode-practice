from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_135 import Solution

MAX_SIZE = 5 * 10**4
MAX_VALUE = 5 * 10**4


def reference_candy(ratings: list[int]) -> int:
    # 按评分拓扑排序，糖果数取通向较低评分邻居的最长路径长度加一。
    candies = [1] * len(ratings)
    for index in sorted(range(len(ratings)), key=ratings.__getitem__):
        for neighbor in (index - 1, index + 1):
            if 0 <= neighbor < len(ratings) and ratings[neighbor] < ratings[index]:
                candies[index] = max(candies[index], candies[neighbor] + 1)
    return sum(candies)


@settings(max_examples=100, derandomize=True)
@given(ratings=st.lists(st.integers(0, MAX_VALUE), min_size=1, max_size=MAX_SIZE))
@example(ratings=[1, 0, 2])
@example(ratings=[1, 2, 2])
@example(ratings=[0])
@example(ratings=[MAX_VALUE])
@example(ratings=[0, MAX_VALUE])
@example(ratings=[MAX_VALUE, 0])
@example(ratings=[0, MAX_VALUE, MAX_VALUE, 0])
@example(ratings=[2, 1, 2])
@example(ratings=[1, 2, 3, 2, 1])
@example(ratings=[1, 3, 4, 5, 2])
@example(ratings=[2, 5, 4, 3, 1])
@example(ratings=[0] * MAX_SIZE)
@example(ratings=[MAX_VALUE] * MAX_SIZE)
@example(ratings=list(range(MAX_SIZE)))
@example(ratings=list(range(MAX_SIZE, 0, -1)))
@example(ratings=[0, MAX_VALUE] * (MAX_SIZE // 2))
@example(
    ratings=list(range(MAX_SIZE // 2)) + list(range(MAX_SIZE // 2, 0, -1))
)
def test_minimum_candy_matches_rating_order_model(ratings: list[int]) -> None:
    assert Solution().candy(ratings.copy()) == reference_candy(ratings)
