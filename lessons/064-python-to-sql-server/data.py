"""Invented practice rows for lesson 064: (OrderID, Region, Amount). The same on every run."""

REGIONS = ["north", "south", "east", "west"]


def _row(order_id, extra=0):
    return (order_id, REGIONS[(order_id - 1) % 4], order_id % 50 + 1 + extra)


FIRST = [_row(i) for i in range(1, 1001)]
SECOND = [_row(i, extra=1) for i in range(901, 1101)]
BAD = [_row(1, extra=500), (5000, "north", -1)]
