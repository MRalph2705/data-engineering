# Think before you build
lessons: 027
Answer these before you write code.

### Five questions
Use: Agree the meaning first.
```text
What decision will this support?   "Do we need more evening staff?"
What is the grain?                 One row per ED attendance.
What is the key?                   attendance_id  (you can test that it is unique)
What is the metric rule?           Within 4 hours / all valid attendances.
What must it agree with?           The row count of the source files.
```

### Layers
Use: Each layer reads only from the layer before it.
```text
raw           raw.sales             source data, never changed
staging       stg_shop__orders      rename, cast, trim; one per source table
intermediate  int_orders_joined     joins that more than one mart needs
mart          fct_orders, dim_customer   facts and dimensions for reports
```
