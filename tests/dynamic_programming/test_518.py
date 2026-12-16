from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.dynamic_programming.problem_518 import Solution

MAX_AMOUNT = 5000
MAX_COINS = 300
MAX_RESULT = 2**31 - 1


def reference_combinations(amount: int, coins: list[int]) -> int:
    # 按面额逐项乘生成函数，在每个余数类累加可选数量。
    counts = [1] + [0] * amount
    for coin in coins:
        if coin > amount:
            continue
        following = [0] * (amount + 1)
        for remainder in range(coin):
            total = 0
            for subtotal in range(remainder, amount + 1, coin):
                total += counts[subtotal]
                following[subtotal] = total
        counts = following
    return counts[amount]


@st.composite
def cases(draw: st.DrawFn) -> tuple[int, list[int]]:
    coins = draw(
        st.lists(st.integers(1, MAX_AMOUNT), min_size=1, max_size=MAX_COINS, unique=True)
    )
    ceiling = draw(st.integers(0, MAX_AMOUNT))
    counts = [1] + [0] * ceiling
    for coin in coins:
        for subtotal in range(coin, ceiling + 1):
            counts[subtotal] = min(MAX_RESULT + 1, counts[subtotal] + counts[subtotal - coin])
    # 先确定结果预算允许的金额，再抽取 amount，不生成超限结果后丢弃样例。
    amounts = [amount for amount, count in enumerate(counts) if count <= MAX_RESULT]
    return amounts[draw(st.integers(0, len(amounts) - 1))], coins


@settings(max_examples=100, derandomize=True)
@given(case=cases())
@example(case=(5, [1, 2, 5]))
@example(case=(3, [2]))
@example(case=(10, [10]))
@example(case=(0, [1]))
@example(case=(0, [MAX_AMOUNT]))
@example(case=(0, list(range(1, MAX_COINS + 1))))
@example(case=(MAX_AMOUNT, [1]))
@example(case=(MAX_AMOUNT, [MAX_AMOUNT]))
@example(case=(MAX_AMOUNT - 1, [MAX_AMOUNT]))
@example(case=(MAX_AMOUNT, [2, 4]))
@example(case=(MAX_AMOUNT - 1, [2, 4]))
@example(case=(MAX_AMOUNT, list(range(MAX_AMOUNT - MAX_COINS + 1, MAX_AMOUNT + 1))))
@example(case=(MAX_AMOUNT, [1, MAX_AMOUNT]))
@example(case=(200, list(range(1, 9))))
@example(case=(5, [5, 2, 1]))
@example(case=(3, [1, 2]))
def test_combinations_match_reference(case: tuple[int, list[int]]) -> None:
    amount, coins = case
    assert Solution().change(amount, coins.copy()) == reference_combinations(amount, coins)
