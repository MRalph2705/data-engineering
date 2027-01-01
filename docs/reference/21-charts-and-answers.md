# Charts and clear answers
lessons: none yet
Give the answer first, then the evidence.

### Which chart
Use: Start from the question.
```text
How did it change?            line; time on the x axis; add the target as a line
Which group is highest?       horizontal bar; sorted; axis starts at 0
How are values spread?        histogram
Do two numbers move together? scatter; together does not mean cause
```

### Line chart with the message as the title
Use: Save a PNG file.
```python setup base
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
```
```python
monthly = clean.groupby(clean["OrderDate"].dt.strftime("%Y-%m"))["Revenue"].sum()
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(monthly.index, monthly.values, marker="o")
ax.set_title("Revenue fell each month from January")
ax.set_ylabel("Revenue (GBP)")
ax.set_ylim(bottom=0)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig("revenue.png", dpi=150, bbox_inches="tight")
print(monthly.tolist())
```

### Three sentences
Use: Write the answer.
```text
Say what happened. Say how sure you are. Say what the reader can do next.
```
