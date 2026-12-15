from hypothesis import example, given, settings
from hypothesis import strategies as st

from libs.greedy.problem_630 import Solution

MAX_COURSES = 10**4
MAX_VALUE = 10**4


def reference_count(courses: list[list[int]]) -> int:
    ordered = sorted(courses, key=lambda course: course[1])
    elapsed = 0
    for duration, deadline in ordered:
        elapsed += duration
        if elapsed > deadline:
            break
    else:
        return len(ordered)

    # 按课程数量记录最早完成时间，不采用堆的候选替换。
    earliest = [0]
    for duration, deadline in ordered:
        for count in range(len(earliest) - 1, -1, -1):
            finish = earliest[count] + duration
            if finish > deadline:
                continue
            if count + 1 == len(earliest):
                earliest.append(finish)
            else:
                earliest[count + 1] = min(earliest[count + 1], finish)
    return len(earliest) - 1


course_cases = st.lists(
    st.lists(st.integers(1, MAX_VALUE), min_size=2, max_size=2),
    min_size=1,
    max_size=MAX_COURSES,
)


@settings(max_examples=100, derandomize=True)
@given(courses=course_cases)
@example(courses=[[100, 200], [200, 1300], [1000, 1250], [2000, 3200]])
@example(courses=[[1, 2]])
@example(courses=[[3, 2], [4, 3]])
@example(courses=[[1, 1]])
@example(courses=[[1, MAX_VALUE]])
@example(courses=[[MAX_VALUE, 1]])
@example(courses=[[MAX_VALUE, MAX_VALUE]])
@example(courses=[[MAX_VALUE, MAX_VALUE - 1]])
@example(courses=[[MAX_VALUE - 1, MAX_VALUE], [1, MAX_VALUE]])
@example(courses=[[1, 1], [MAX_VALUE, MAX_VALUE]])
@example(courses=[[5, 5], [4, 6], [2, 6]])
@example(courses=[[4, 5], [3, 5], [2, 5]])
@example(courses=[[3, 3], [2, 3], [1, 3]])
@example(courses=[[1, 3], [1, 2], [1, 1]])
@example(courses=[[1, 1], [2, 2], [3, 3]])
@example(courses=[[1, 1]] * MAX_COURSES)
@example(courses=[[1, MAX_VALUE]] * MAX_COURSES)
@example(courses=[[MAX_VALUE, 1]] * MAX_COURSES)
@example(courses=[[MAX_VALUE, MAX_VALUE]] * MAX_COURSES)
@example(courses=[[duration, MAX_VALUE] for duration in range(MAX_VALUE, 0, -1)])
def test_maximum_courses_match_completion_model(courses: list[list[int]]) -> None:
    expected = reference_count(courses)
    result = Solution().scheduleCourse([course.copy() for course in courses])
    assert result == expected
