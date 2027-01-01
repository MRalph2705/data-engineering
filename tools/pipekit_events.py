"""Deterministic event data for the Pipelines lessons (042 and 043). Pure Python. No random module.

    make_events(n, users)   a list of dicts: id, user, amount, ts

The numbers come from a small linear congruential generator, so they are the same on every run, on every
Python version and on every computer.
"""


def make_events(n=60, users=6, seed=12345):
    events = []
    state = seed
    for i in range(n):
        state = (state * 1103515245 + 12345) % 2147483648
        user = "user-%d" % ((state >> 8) % users)
        state = (state * 1103515245 + 12345) % 2147483648
        amount = 1 + (state >> 8) % 50
        events.append({"id": i, "user": user, "amount": amount, "ts": i})
    return events


if __name__ == "__main__":
    for event in make_events(5):
        print(event)
    print(sum(e["amount"] for e in make_events(60)))
