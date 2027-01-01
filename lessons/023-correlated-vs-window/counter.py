"""Count the rows that each method touches. Run it with: python counter.py

The task: for each order, find the average Amount of the EARLIER orders of the same customer.
Three plans are modelled. A "touch" is one read of one row of the table.

  correlated_scan      For each outer row, the inner query reads the WHOLE table.
                       This is the plan with no index and no help from the optimizer.
  correlated_indexed   For each outer row, the inner query reads only the rows of the same customer.
                       This is the plan when an index on CustomerID exists.
  window               One pass over the rows, after they are sorted by customer and by order.

The model is small on purpose. It counts reads of rows. It does not count the sort that the window plan needs.
It does not model the plans of SQL Server. SQL Server can choose a better plan than the first one.
No random numbers are used, so the output is the same on every run.
"""


def make_rows(customers, per_customer):
    """Return rows (order_id, customer_id, amount). A higher order_id is a later order."""
    rows = []
    order_id = 0
    for _ in range(per_customer):
        for customer in range(1, customers + 1):
            order_id += 1
            rows.append((order_id, customer, 10 + (order_id * 7) % 90))
    return rows


def _average(total, count):
    return round(total / count, 2) if count else None


def correlated_scan(rows):
    touched, result = 0, {}
    for order_id, customer, _ in rows:            # the outer row
        touched += 1
        total = count = 0
        for other_id, other_customer, other_amount in rows:   # the inner query reads the whole table
            touched += 1
            if other_customer == customer and other_id < order_id:
                total += other_amount
                count += 1
        result[order_id] = _average(total, count)
    return result, touched


def correlated_indexed(rows):
    by_customer = {}
    for row in rows:                               # building the index is not counted
        by_customer.setdefault(row[1], []).append(row)
    touched, result = 0, {}
    for order_id, customer, _ in rows:
        touched += 1
        total = count = 0
        for other_id, _, other_amount in by_customer[customer]:   # only the rows of this customer
            touched += 1
            if other_id < order_id:
                total += other_amount
                count += 1
        result[order_id] = _average(total, count)
    return result, touched


def window(rows):
    touched, result = 0, {}
    total, count = {}, {}
    for order_id, customer, amount in sorted(rows, key=lambda r: (r[1], r[0])):   # the sort is not counted
        touched += 1
        result[order_id] = _average(total.get(customer, 0), count.get(customer, 0))   # the rows BEFORE this one
        total[customer] = total.get(customer, 0) + amount
        count[customer] = count.get(customer, 0) + 1
    return result, touched


def report(customers, per_customer):
    rows = make_rows(customers, per_customer)
    a, scan = correlated_scan(rows)
    b, indexed = correlated_indexed(rows)
    c, one_pass = window(rows)
    assert a == b == c, "The three plans must give the same answer."
    print(f"{customers} customers x {per_customer} orders = {len(rows)} rows")
    print(f"  correlated, no index : {scan:>12,} rows touched")
    print(f"  correlated, indexed  : {indexed:>12,} rows touched")
    print(f"  window, one pass     : {one_pass:>12,} rows touched")


if __name__ == "__main__":
    report(3, 4)
    print()
    report(100, 50)
