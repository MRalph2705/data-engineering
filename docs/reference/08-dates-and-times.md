# Dates and times
lessons: 008, 017
Use `.dt` on a date column. Store times in UTC. Change to local time only to display them.

```python setup base
import numpy as np
```

### Parts of a date and period keys
Use: Year, month, weekday and "2026-01".
```python
d = df["OrderDate"]
print(d.dt.year.iloc[0], d.dt.month.iloc[0], d.dt.day_name().iloc[0])
print(d.dt.strftime("%Y-%m").iloc[0])
```

### Month start and month end
Use: Like DATEFROMPARTS and EOMONTH.
```python
d = df["OrderDate"]
print(d.dt.to_period("M").dt.to_timestamp().iloc[0].date())
print((d + pd.offsets.MonthEnd(0)).iloc[0].date())
```

### Difference and add days
Use: Days to ship. Payment due date.
```python
ship = df["OrderDate"] + pd.Timedelta(days=2)
print((ship - df["OrderDate"]).dt.days.iloc[0])
print((df["OrderDate"] + pd.Timedelta(days=30)).iloc[0].date())
```
Trap: .dt.seconds drops whole days. Use .dt.total_seconds().

### Working days (NETWORKDAYS)
Use: Count working days, both ends included.
```python
start, end = np.datetime64("2026-04-01"), np.datetime64("2026-04-10")
holidays = ["2026-04-03", "2026-04-06"]          # Good Friday, Easter Monday
print(np.busday_count(start, end + 1, holidays=holidays))
```
Trap: busday_count leaves out the end date. Add 1 day. Give it the holidays.

### Calendar and resample
Use: Make a date table. Weekly totals with empty weeks as 0.
```python
print(len(pd.date_range("2026-01-01", "2026-12-31", freq="D")))
print(clean.set_index("OrderDate").resample("W")["Revenue"].sum().head(4))
```

### Now and today
Use: Record a load time.
```python volatile
print(pd.Timestamp.now(tz="UTC"))
print(pd.Timestamp.today().normalize())
```

### UTC to UK time
Use: Show UTC times with British Summer Time.
```python
ts = pd.Series(pd.to_datetime(["2026-01-15 12:00", "2026-07-15 12:00"]))
print(ts.dt.tz_localize("UTC").dt.tz_convert("Europe/London"))
```

### Last N days
Use: Orders in the 30 days up to a date. Give the date, so a rerun gives the same rows.
```python
as_of = pd.Timestamp("2026-03-05")
print(df[(df["OrderDate"] > as_of - pd.Timedelta(days=30)) & (df["OrderDate"] <= as_of)]["OrderID"].tolist())
```
