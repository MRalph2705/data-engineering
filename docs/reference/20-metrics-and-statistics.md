# Metrics and statistics
lessons: none yet
A metric is a rule, not only a number. Write the rule one time, in one place.

```python setup
import pandas as pd
```

### Rate: do not average the rates
Use: Divide the total by the total.
```python
sites = pd.DataFrame({"site": ["A", "B"], "seen": [1000, 100], "on_time": [600, 99]})
rates = 100 * sites["on_time"] / sites["seen"]
print("wrong", round(rates.mean(), 1))
print("right", round(100 * sites["on_time"].sum() / sites["seen"].sum(), 1))
```

### Skewed values
Use: For waits, show the median and the 90th percentile.
```python
waits = pd.Series([5, 6, 7, 8, 9, 10, 240])
print(round(waits.mean(), 1), waits.quantile([0.5, 0.9]).round(1).tolist())
```

### Fair comparison and small groups
Use: Rules for reading a number.
```text
Compare April with April: season and weekday change demand.
Show the count next to the rate: 1 of 2 is 50%, and tells you very little.
Most month-to-month moves are normal variation: use an SPC chart.
```

### Limits for an SPC chart (XmR)
Use: A point outside the limits needs a reason.
```python
def spc_limits(values: pd.Series) -> dict:
    mean = values.mean()
    moving_range = values.diff().abs().mean()
    limits = {"mean": mean, "lower": mean - 2.66 * moving_range, "upper": mean + 2.66 * moving_range}
    return {name: round(float(value), 1) for name, value in limits.items()}

print(spc_limits(pd.Series([52, 49, 51, 50, 53, 48, 70])))
```
