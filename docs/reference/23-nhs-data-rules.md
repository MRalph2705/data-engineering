# NHS data rules
lessons: 068
These rules are for made-up practice data. At work, follow the NHS Data Dictionary and local policy.

### NHS number check digit
Use: 10 digits. The last digit is a Modulus 11 check. Store it as text. A valid number can still be the wrong person.
Checked 1 January 2027: https://en.wikipedia.org/wiki/NHS_number
```python
def nhs_number_ok(number: str) -> bool:
    if len(number) != 10 or not number.isdigit():
        return False
    total = sum(int(d) * w for d, w in zip(number[:9], range(10, 1, -1)))
    check = 11 - total % 11
    check = 0 if check == 11 else check
    return check != 10 and check == int(number[9])

for number in ["9434765919", "9434765918", "9990000000"]:
    print(number, nhs_number_ok(number))
```
Numbers that start with 999 are kept for tests. Never put a real number in a practice file.

### Measures and traps
Use: Common definitions. Check them against the Data Dictionary before you use them.
```text
Episode and spell   an episode is one consultant's care; a spell is the whole stay
Four-hour standard  arrival to departure within 4 hours; show department types separately
RTT                 under 18 weeks from clock start; open and completed pathways differ
DNA rate            DNA / (attended + DNA); cancellations are not in the bottom number
Length of stay      count midnights; a same-day stay is 0
Bed occupancy       occupied / available beds at midnight; it misses day cases
Readmission         emergency return within 30 days; published measures exclude more
IMD decile          1 most deprived, 10 least; describes an area, not a person
```

### Current targets (England)
Use: These change. Checked 1 January 2027.
```text
A&E four-hour:   82% by March 2027
RTT 18 weeks:    national 70% for 2026/27; 92% by the end of 2028/29
Source: https://www.england.nhs.uk/long-read/medium-term-planning-framework-delivering-change-together-2026-27-to-2028-29/
```

### Protect patients
Use: Every time.
```text
Use the fewest columns that answer the question.
Remove or replace identifiers before you share.
Hide small counts; use the limit in local policy.
Check that totals do not reveal a hidden count.
Never put patient data in Git, email or an AI tool that is not approved.
```
