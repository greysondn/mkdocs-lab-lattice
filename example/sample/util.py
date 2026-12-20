"""
Helpers for the sample package.
"""


def clamp(value:int, low:int, high:int) -> int:
    """
    Keep a number between two limits.

    Args:
        value: the number
        low: the smallest result
        high: the largest result

    Returns:
        The number, or the nearest limit if it is outside them.
    """
    ret = value

    if ret < low:
        ret = low

    if ret > high:
        ret = high

    return ret
