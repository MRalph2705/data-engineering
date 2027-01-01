"""Lesson 067: checking AI output.  (Python 3.9 or newer and pytest.)

BRIEF
The four functions that start with ai_ look correct. Each one has a fault.
The course author wrote them to act like AI output. They are not a record of a real AI session.
Do not edit them. For each one, write a test that fails on the fault, and write your own correct function.

PROBLEM CARD (write one line after each word)
# Understand:
# Plan:
# Carry out:
# Look back:
"""


def ai_average_wait(waits):
    """Return the average wait in minutes. Handles missing values."""
    total = sum(w or 0 for w in waits)
    return total / len(waits)


def ai_clinic_totals(visits, clinics):
    """Return total minutes for each clinic name."""
    totals = {}
    for visit in visits:
        for clinic in clinics:
            if visit["code"] == clinic["code"]:
                totals[clinic["name"]] = totals.get(clinic["name"], 0) + visit["minutes"]
    return totals


def ai_month_of(text):
    """Return the month number of a date such as "05/01/2026"."""
    return int(text.split("/")[0])


def ai_unique_codes(codes):
    """Return the sorted unique clinic codes."""
    return sorted(codes.unique())


# YOUR CODE STARTS HERE

# EXPLAIN: (Write 3 to 5 sentences here. The README has the three questions. Keep each line as a # comment.)
