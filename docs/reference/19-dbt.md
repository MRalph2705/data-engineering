# dbt
lessons: none yet
dbt runs your SELECT statements in the right order, tests them and documents them.
Tested on 1 January 2027 with dbt Core 1.12.8 and dbt-duckdb 1.12.0. dbt Core 2.0 was announced on 1 June 2026 and changes behaviour: https://docs.getdbt.com/blog/dbt-core-v2-is-here
Check your team's version before you copy a command.

### A model with tests
Use: models/fct_orders.sql. The filter reads the last 3 days again to catch late rows. unique_key stops repeats.
```sql dbt: models/fct_orders.sql
{{ config(materialized='incremental', unique_key='order_id') }}

select order_id, order_date, qty * unit_price as revenue
from {{ ref('stg_shop__orders') }}
{% if is_incremental() %}
where order_date >= (select max(order_date) - interval 3 day from {{ this }})
{% endif %}
```
The interval line is DuckDB SQL. On SQL Server use dateadd(day, -3, max(order_date)).

### Its tests
Use: models/_shop.yml. Check the rows after each build.
```yaml dbt: models/_shop.yml
models:
  - name: fct_orders
    description: One row per order.
    columns:
      - name: order_id
        data_tests: [unique, not_null]
```

### The staging model it reads
Use: models/stg_shop__orders.sql.
```sql dbt: models/stg_shop__orders.sql
select 1001 as order_id, date '2026-01-05' as order_date, 2 as qty, 800 as unit_price
union all
select 1002, date '2026-01-09', 10, 15
```

### Commands
Use: build runs models, tests, seeds and snapshots in order. Run twice: the second run is incremental.
```bash dbtrun
dbt build
dbt build --select stg_shop__orders+
dbt compile --select fct_orders
dbt docs generate
```
Also: dbt seed loads small CSV files from Git. dbt snapshot keeps SCD type 2 history. source() reads raw tables. ref() reads another model.
