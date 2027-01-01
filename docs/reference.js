window.REFERENCE = [
 {
  "id": "01-core-python",
  "title": "Core Python",
  "lessons": "009, 010, 011, 012, 013",
  "intro": [
   "Learn these before pandas. Pipelines use them for settings, file lists and control flow."
  ],
  "setup": "",
  "entries": [
   {
    "title": "Variables and types",
    "text": [
     "Use: Store values. Type hints help your editor find errors. Python does not enforce them."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "qty: int = 5\nprice: float = 40.0\nname: str = \"Delta\"\nprint(type(qty).__name__, type(price).__name__, type(name).__name__)",
      "status": "Run",
      "output": "int float str"
     }
    ]
   },
   {
    "title": "f-string",
    "text": [
     "Use: Put values inside text, for example in a log message."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "rows, secs = 1234567, 0.3456\nprint(f\"Loaded {rows:,} rows in {secs:.1f}s\")",
      "status": "Run",
      "output": "Loaded 1,234,567 rows in 0.3s"
     }
    ]
   },
   {
    "title": "List, set, tuple, dictionary",
    "text": [
     "Use: List keeps order. Set removes repeats. Tuple is a fixed group. Dictionary looks a value up by key."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "regions = [\"North\", \"South\", \"East\"]\nprices = {\"Laptop\": 800, \"Mouse\": 15}\nunique = set([\"Birch\", \"Birch\", \"Cobalt\"])\nkey = (\"North\", 2026)\nprint(regions[0], prices[\"Mouse\"], sorted(unique), key)",
      "status": "Run",
      "output": "North 15 ['Birch', 'Cobalt'] ('North', 2026)"
     }
    ]
   },
   {
    "title": "Loop with enumerate",
    "text": [
     "Use: Get a counter and the value together."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "for i, region in enumerate([\"North\", \"South\"], start=1):\n    print(i, region)",
      "status": "Run",
      "output": "1 North\n2 South"
     }
    ]
   },
   {
    "title": "zip",
    "text": [
     "Use: Pair two lists, for example into a dictionary."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(dict(zip([\"a\", \"b\"], [1, 2])))",
      "status": "Run",
      "output": "{'a': 1, 'b': 2}"
     }
    ]
   },
   {
    "title": "Comprehensions",
    "text": [
     "Use: Make a new list or dictionary in one line."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print([q * 2 for q in [1, 2, 3] if q > 1])\nprices = {\"Laptop\": 800, \"Mouse\": 15}\nprint({product: round(value * 1.2, 2) for product, value in prices.items()})",
      "status": "Run",
      "output": "[4, 6]\n{'Laptop': 960.0, 'Mouse': 18.0}"
     }
    ]
   },
   {
    "title": "Function with a default and **kwargs",
    "text": [
     "Use: Put repeated logic in one place. A default is the value used when the caller gives none.",
     "Trap: do not use a list as a default value. Python makes it once and shares it between calls. Use None."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def revenue(qty, price=800):\n    return qty * price\n\ndef log(message, **context):\n    print(message, context)\n\nprint(revenue(2), revenue(10, 15))\nlog(\"load finished\", rows=5, table=\"stg.Sales\")",
      "status": "Run",
      "output": "1600 150\nload finished {'rows': 5, 'table': 'stg.Sales'}"
     }
    ]
   },
   {
    "title": "sorted with lambda",
    "text": [
     "Use: Sort a list of dictionaries by one field."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "rows = [{\"id\": 1, \"qty\": 2}, {\"id\": 2, \"qty\": 10}]\nprint(sorted(rows, key=lambda r: r[\"qty\"], reverse=True))",
      "status": "Run",
      "output": "[{'id': 2, 'qty': 10}, {'id': 1, 'qty': 2}]"
     }
    ]
   },
   {
    "title": "Dataclass",
    "text": [
     "Use: A record type for one row."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "from dataclasses import dataclass\n\n@dataclass\nclass Order:\n    id: int\n    qty: int\n\nprint(Order(1001, 2))",
      "status": "Run",
      "output": "Order(id=1001, qty=2)"
     }
    ]
   },
   {
    "title": "Generator",
    "text": [
     "Use: Read a large file one line at a time. Memory use stays small."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def read_lines(path):\n    with open(path, encoding=\"utf-8\") as f:\n        yield from f\n\nwith open(\"three.txt\", \"w\", encoding=\"utf-8\") as f:\n    f.write(\"a\\nb\\nc\\n\")\nfor line in read_lines(\"three.txt\"):\n    print(line.strip())",
      "status": "Run",
      "output": "a\nb\nc"
     }
    ]
   }
  ]
 },
 {
  "id": "02-files-and-paths",
  "title": "Files and paths",
  "lessons": "014",
  "intro": [
   "Use pathlib for paths. Use `with` to open files, so Python always closes them."
  ],
  "setup": "from pathlib import Path\nimport csv, json\n\nlanding = Path(\"data/landing\")\nlanding.mkdir(parents=True, exist_ok=True)\nfor month in (\"03\", \"04\"):\n    (landing / f\"sales_2026_{month}.csv\").write_text(\"OrderID,Qty\\n1001,2\\n1002,10\\n\", encoding=\"utf-8\")",
  "entries": [
   {
    "title": "Join and list paths",
    "text": [
     "Use: Find all monthly files in a folder."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "for path in sorted(landing.glob(\"sales_*.csv\")):\n    print(path.name, path.stat().st_size > 0)",
      "status": "Run",
      "output": "sales_2026_03.csv True\nsales_2026_04.csv True"
     }
    ]
   },
   {
    "title": "Make a folder and move a file",
    "text": [
     "Use: Archive a file after a successful load.",
     "Trap: on Windows, rename fails when the target file exists. Use replace() to overwrite."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "archive = Path(\"data/archive\")\narchive.mkdir(parents=True, exist_ok=True)\nsource = landing / \"sales_2026_03.csv\"\nsource.rename(archive / source.name)\nprint(sorted(p.name for p in archive.iterdir()))",
      "status": "Run",
      "output": "['sales_2026_03.csv']"
     }
    ]
   },
   {
    "title": "Read CSV without pandas",
    "text": [
     "Use: One row at a time. Every value is text."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "with open(landing / \"sales_2026_04.csv\", newline=\"\", encoding=\"utf-8\") as f:\n    for row in csv.DictReader(f):\n        print(row[\"OrderID\"], int(row[\"Qty\"]))",
      "status": "Run",
      "output": "1001 2\n1002 10"
     }
    ]
   },
   {
    "title": "JSON",
    "text": [
     "Use: Read settings. Save a run summary."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "with open(\"summary.json\", \"w\", encoding=\"utf-8\") as f:\n    json.dump({\"rows\": 5, \"ok\": True}, f, indent=2)\nwith open(\"summary.json\", encoding=\"utf-8\") as f:\n    print(json.load(f))",
      "status": "Run",
      "output": "{'rows': 5, 'ok': True}"
     }
    ]
   },
   {
    "title": "Example: load first, then archive",
    "text": [
     "Use: Process new files. Move them only after the data is safe.",
     "Trap: if you move a file before the load succeeds, a failed run loses it from the queue."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import pandas as pd\n\narchive = Path(\"data/archive\")\narchive.mkdir(parents=True, exist_ok=True)\npaths = sorted(landing.glob(\"sales_*.csv\"))\nall_sales = pd.concat(\n    [pd.read_csv(p).assign(SourceFile=p.name) for p in paths], ignore_index=True)\nall_sales.to_csv(\"loaded.csv\", index=False)        # stands for your database load\nfor p in paths:                                    # only after the load succeeded\n    p.replace(archive / p.name)\nprint(len(all_sales), \"rows,\", len(paths), \"files archived\")",
      "status": "Run",
      "output": "4 rows, 2 files archived"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "03-load-and-inspect",
  "title": "pandas: load and inspect",
  "lessons": "017",
  "intro": [
   "A DataFrame is a table in memory. Inspect the data before you change it."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "read_csv with dates and types",
    "text": [
     "Use: Set types when you load. This stops wrong types."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "typed = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"],\n                    dtype={\"OrderID\": \"int64\", \"Region\": \"category\"})\nprint(typed.dtypes)",
      "status": "Run",
      "output": "OrderID               int64\nOrderDate    datetime64[us]\nCustomer                str\nRegion             category\nProduct                 str\nQty                   int64\nUnitPrice             int64\ndtype: object"
     }
    ]
   },
   {
    "title": "UK dates",
    "text": [
     "Use: Read 05/01/2026 as 5 January.",
     "Trap: without date_format or dayfirst=True, pandas reads it as 1 May."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import io\ntext = \"OrderID,OrderDate\\n1,05/01/2026\\n\"\nuk = pd.read_csv(io.StringIO(text), parse_dates=[\"OrderDate\"], date_format=\"%d/%m/%Y\")\nprint(uk[\"OrderDate\"].iloc[0].strftime(\"%d %B %Y\"))",
      "status": "Run",
      "output": "05 January 2026"
     }
    ]
   },
   {
    "title": "Excel, Parquet and JSON",
    "text": [
     "Use: Load other formats. Excel needs openpyxl. Parquet needs pyarrow."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "df.to_excel(\"sales.xlsx\", sheet_name=\"Sales\", index=False)\ndf.to_parquet(\"sales.parquet\", index=False)\ndf.head(2).to_json(\"orders.json\", orient=\"records\", date_format=\"iso\")\nprint(pd.read_excel(\"sales.xlsx\", sheet_name=\"Sales\").shape)\nprint(pd.read_parquet(\"sales.parquet\").shape)\nprint(pd.read_json(\"orders.json\").shape)",
      "status": "Run",
      "output": "(6, 7)\n(6, 7)\n(2, 7)"
     }
    ]
   },
   {
    "title": "head, shape, info",
    "text": [
     "Use: First look at a table."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df.head(3))\nprint(df.shape)\ndf.info(memory_usage=False)",
      "status": "Run",
      "output": "   OrderID  OrderDate    Customer Region  Product  Qty  UnitPrice\n0     1001 2026-01-05   acme ltd   North   Laptop    2        800\n1     1002 2026-01-09   Birch Ltd  South    Mouse   10         15\n2     1003 2026-02-14  Cobalt Ltd  North  Monitor    3        200\n(6, 7)\n<class 'pandas.DataFrame'>\nRangeIndex: 6 entries, 0 to 5\nData columns (total 7 columns):\n #   Column     Non-Null Count  Dtype         \n---  ------     --------------  -----         \n 0   OrderID    6 non-null      int64         \n 1   OrderDate  6 non-null      datetime64[us]\n 2   Customer   6 non-null      str           \n 3   Region     6 non-null      str           \n 4   Product    6 non-null      str           \n 5   Qty        6 non-null      int64         \n 6   UnitPrice  6 non-null      int64         \ndtypes: datetime64[us](1), int64(3), str(3)"
     }
    ]
   },
   {
    "title": "describe and value_counts",
    "text": [
     "Use: Summary of number columns. Count of each value."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[[\"Qty\", \"UnitPrice\"]].describe().round(1))\nprint(df[\"Region\"].value_counts())",
      "status": "Run",
      "output": "        Qty  UnitPrice\ncount   6.0        6.0\nmean    4.3      315.8\nstd     3.2      380.8\nmin     1.0       15.0\n25%     2.2       40.0\n50%     4.0      120.0\n75%     5.0      650.0\nmax    10.0      800.0\nRegion\nSouth    3\nNorth    2\nEast     1\nName: count, dtype: int64"
     }
    ]
   },
   {
    "title": "Missing, distinct and repeated rows",
    "text": [
     "Use: Check quality before you trust a total."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df.isna().sum().sum())\nprint(df[\"Customer\"].nunique())\nbusiness_key = [\"OrderDate\", \"Customer\", \"Product\", \"Qty\"]\nprint(df.duplicated(subset=business_key).sum())",
      "status": "Run",
      "output": "0\n4\n1"
     }
    ]
   },
   {
    "title": "Check a column type",
    "text": [
     "Use: In pandas 3, text columns have type str, not object."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[\"Customer\"].dtype, df[\"Qty\"].dtype)\nprint(pd.api.types.is_numeric_dtype(df[\"Qty\"]), pd.api.types.is_numeric_dtype(df[\"Customer\"]))",
      "status": "Run",
      "output": "str int64\nTrue False"
     }
    ]
   },
   {
    "title": "Save the result",
    "text": [
     "Use: Save a clean table."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "clean.to_csv(\"clean.csv\", index=False)\nprint(len(pd.read_csv(\"clean.csv\")))",
      "status": "Run",
      "output": "5"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "04-clean",
  "title": "pandas: clean",
  "lessons": "017",
  "intro": [
   "Use `.str` for text. Use `pd.to_numeric` for types. Methods return a new object, so assign the result."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Trim and proper case",
    "text": [
     "Use: Change \" acme ltd \" to \"Acme Ltd\"."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "names = df[\"Customer\"].str.strip().str.title()\nprint(names.iloc[0])",
      "status": "Run",
      "output": "Acme Ltd"
     }
    ]
   },
   {
    "title": "Replace text and extract with a pattern",
    "text": [
     "Use: Remove dashes. Get the email domain."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(customers[\"Phone\"].str.replace(\"-\", \"\", regex=False).iloc[0])\nprint(customers[\"Email\"].str.extract(r\"@(.+)$\")[0].iloc[0])",
      "status": "Run",
      "output": "01134960001\nacme.example"
     }
    ]
   },
   {
    "title": "Split one column into two",
    "text": [
     "Use: Split at the first space. Trim first, or the first part is empty."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "parts = df[\"Customer\"].str.strip().str.split(\" \", n=1, expand=True)\nparts.columns = [\"First\", \"Rest\"]\nprint(parts.head(2))",
      "status": "Run",
      "output": "   First Rest\n0   acme  ltd\n1  Birch  Ltd"
     }
    ]
   },
   {
    "title": "Rename columns",
    "text": [
     "Use: Lower-case all names for a database load. Keep the result in a new name.",
     "Trap: after you lower-case df itself, df[\"Qty\"] raises KeyError."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "for_sql = df.rename(columns=str.lower).rename(columns={\"qty\": \"quantity\"})\nprint(list(for_sql.columns))",
      "status": "Run",
      "output": "['orderid', 'orderdate', 'customer', 'region', 'product', 'quantity', 'unitprice']"
     }
    ]
   },
   {
    "title": "Text to number and date",
    "text": [
     "Use: Bad values become empty, not an error. Like TRY_CONVERT."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(pd.to_numeric(pd.Series([\"2\", \"ten\"]), errors=\"coerce\"))\nprint(pd.to_datetime(pd.Series([\"2026-01-05\", \"2026-13-01\"]), format=\"%Y-%m-%d\", errors=\"coerce\"))",
      "status": "Run",
      "output": "0    2.0\n1    NaN\ndtype: float64\n0   2026-01-05\n1          NaT\ndtype: datetime64[us]"
     }
    ]
   },
   {
    "title": "Fill, drop and replace empty values",
    "text": [
     "Use: Like COALESCE. Make all kinds of empty the same first."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "s = pd.Series([\"SME\", \"N/A\", \"\"])\ns = s.replace({\"N/A\": pd.NA, \"\": pd.NA})\nprint(s.fillna(\"Unknown\").tolist())\nprint(s.dropna().tolist())",
      "status": "Run",
      "output": "['SME', 'Unknown', 'Unknown']\n['SME']"
     }
    ]
   },
   {
    "title": "Drop duplicates",
    "text": [
     "Use: Remove the repeated order 1006."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "business_key = [\"OrderDate\", \"Customer\", \"Product\", \"Qty\"]\nprint(len(df.drop_duplicates(subset=business_key, keep=\"first\")))",
      "status": "Run",
      "output": "5"
     }
    ]
   },
   {
    "title": "Map codes and clip values",
    "text": [
     "Use: Change names to codes. Change negative numbers to 0."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[\"Region\"].map({\"North\": \"N\", \"South\": \"S\", \"East\": \"E\"}).tolist())\nprint(pd.Series([-2, 5]).clip(lower=0).tolist())",
      "status": "Run",
      "output": "['N', 'S', 'N', 'E', 'S', 'S']\n[0, 5]"
     }
    ]
   },
   {
    "title": "Example: one clean function",
    "text": [
     "Use: One place for the cleaning rules. Then you can test it."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def clean_sales(raw: pd.DataFrame) -> pd.DataFrame:\n    return (\n        raw\n        .assign(\n            Customer=lambda d: d[\"Customer\"].str.strip().str.title(),\n            Qty=lambda d: pd.to_numeric(d[\"Qty\"], errors=\"coerce\"),\n        )\n        .dropna(subset=[\"OrderID\", \"Qty\"])\n        .drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\n        .reset_index(drop=True)\n    )\n\nresult = clean_sales(df)\nprint(len(result), result.loc[0, \"Customer\"])",
      "status": "Run",
      "output": "5 Acme Ltd"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "05-select-filter-sort",
  "title": "pandas: select, filter, sort, new columns",
  "lessons": "017",
  "intro": [
   "Use `.loc` for conditions and `.iloc` for positions. Put each condition in brackets. Use `&`, `|` and `~`, not and, or, not."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Select columns",
    "text": [
     "Use: Keep only what you need."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[[\"OrderID\", \"Qty\"]].head(2))",
      "status": "Run",
      "output": "   OrderID  Qty\n0     1001    2\n1     1002   10"
     }
    ]
   },
   {
    "title": "Filter rows",
    "text": [
     "Use: Like WHERE."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[df[\"Region\"] == \"North\"][\"OrderID\"].tolist())\nprint(df[(df[\"Region\"] == \"North\") & (df[\"Qty\"] > 2)][\"OrderID\"].tolist())",
      "status": "Run",
      "output": "[1001, 1003]\n[1003]"
     }
    ]
   },
   {
    "title": "isin, contains, query",
    "text": [
     "Use: Like IN and LIKE."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[df[\"Product\"].isin([\"Laptop\", \"Monitor\"])][\"OrderID\"].tolist())\nprint(df[df[\"Product\"].str.contains(\"board\", case=False)][\"OrderID\"].tolist())\nprint(df.query(\"Region == 'South' and Qty >= 5\")[\"OrderID\"].tolist())",
      "status": "Run",
      "output": "[1001, 1003, 1004]\n[1005, 1006]\n[1002, 1005, 1006]"
     }
    ]
   },
   {
    "title": "A date range",
    "text": [
     "Use: All of February, also when times exist.",
     "Trap: between(\"2026-02-01\", \"2026-02-28\") stops at 00:00 on the last day."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "feb = df[(df[\"OrderDate\"] >= \"2026-02-01\") & (df[\"OrderDate\"] < \"2026-03-01\")]\nprint(feb[\"OrderID\"].tolist())",
      "status": "Run",
      "output": "[1003, 1004]"
     }
    ]
   },
   {
    "title": "Set values on matching rows",
    "text": [
     "Use: Change only some rows.",
     "Trap: out[out[\"Qty\"] > 5][\"Flag\"] = \"Bulk\" changes a copy. In pandas 3 it never changes out."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "out = df.copy()\nout.loc[out[\"Qty\"] > 5, \"Flag\"] = \"Bulk\"\nprint(out[\"Flag\"].fillna(\"-\").tolist())",
      "status": "Run",
      "output": "['-', 'Bulk', '-', '-', '-', '-']"
     }
    ]
   },
   {
    "title": "iloc",
    "text": [
     "Use: First 3 rows and first 2 columns."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df.iloc[0:3, 0:2])",
      "status": "Run",
      "output": "   OrderID  OrderDate\n0     1001 2026-01-05\n1     1002 2026-01-09\n2     1003 2026-02-14"
     }
    ]
   },
   {
    "title": "New column",
    "text": [
     "Use: Add revenue. The total includes the repeated order."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "out = df.assign(Revenue=lambda d: d[\"Qty\"] * d[\"UnitPrice\"])\nprint(out[\"Revenue\"].sum())",
      "status": "Run",
      "output": "3550"
     }
    ]
   },
   {
    "title": "IF and CASE WHEN",
    "text": [
     "Use: np.where is one condition. np.select is many."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import numpy as np\nprint(np.where(clean[\"Revenue\"] >= 500, \"Large\", \"Small\").tolist())\nprint(np.select([clean[\"Revenue\"] >= 1000, clean[\"Revenue\"] >= 200], [\"A\", \"B\"], default=\"C\").tolist())",
      "status": "Run",
      "output": "['Large', 'Small', 'Large', 'Large', 'Small']\n['A', 'C', 'B', 'B', 'B']"
     }
    ]
   },
   {
    "title": "Sort and top n",
    "text": [
     "Use: Like ORDER BY and TOP (3)."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.sort_values([\"Region\", \"Revenue\"], ascending=[True, False])[[\"Region\", \"Revenue\"]])\nprint(clean.nlargest(3, \"Revenue\")[\"OrderID\"].tolist())",
      "status": "Run",
      "output": "  Region  Revenue\n3   East      800\n0  North     1600\n2  North      600\n4  South      200\n1  South      150\n[1001, 1004, 1003]"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "06-group-and-window",
  "title": "pandas: group, pivot and window",
  "lessons": "017, 018, 019, 020, 021",
  "intro": [
   "groupby is GROUP BY. transform, rank and shift act like window functions. These use the 5 clean rows."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Group and sum",
    "text": [
     "Use: Revenue per region.",
     "Trap: groupby drops rows with an empty group value. Use dropna=False to keep them."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.groupby(\"Region\")[\"Revenue\"].sum())",
      "status": "Run",
      "output": "Region\nEast      800\nNorth    2200\nSouth     350\nName: Revenue, dtype: int64"
     }
    ]
   },
   {
    "title": "Named aggregations",
    "text": [
     "Use: Several totals with clear names."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.groupby(\"Region\").agg(\n    Orders=(\"OrderID\", \"count\"), Revenue=(\"Revenue\", \"sum\"),\n    AvgQty=(\"Qty\", \"mean\"), Customers=(\"Customer\", \"nunique\")))",
      "status": "Run",
      "output": "        Orders  Revenue  AvgQty  Customers\nRegion                                    \nEast         1      800     1.0          1\nNorth        2     2200     2.5          2\nSouth        2      350     7.5          2"
     }
    ]
   },
   {
    "title": "Group by month",
    "text": [
     "Use: Revenue per month."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.groupby(clean[\"OrderDate\"].dt.to_period(\"M\"))[\"Revenue\"].sum())",
      "status": "Run",
      "output": "OrderDate\n2026-01    1750\n2026-02    1400\n2026-03     200\nFreq: M, Name: Revenue, dtype: int64"
     }
    ]
   },
   {
    "title": "Filter groups (HAVING)",
    "text": [
     "Use: Keep customers with more than one order."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.groupby(\"Customer\").filter(lambda g: len(g) > 1)[\"OrderID\"].tolist())",
      "status": "Run",
      "output": "[1002, 1004]"
     }
    ]
   },
   {
    "title": "Pivot and crosstab",
    "text": [
     "Use: An Excel-style pivot table."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.pivot_table(index=\"Product\", columns=\"Region\", values=\"Revenue\",\n                        aggfunc=\"sum\", fill_value=0))\nprint(pd.crosstab(clean[\"Region\"], clean[\"Product\"]))",
      "status": "Run",
      "output": "Region    East  North  South\nProduct                     \nKeyboard     0      0    200\nLaptop     800   1600      0\nMonitor      0    600      0\nMouse        0      0    150\nProduct  Keyboard  Laptop  Monitor  Mouse\nRegion                                   \nEast            0       1        0      0\nNorth           0       1        1      0\nSouth           1       0        0      1"
     }
    ]
   },
   {
    "title": "Share of group (transform)",
    "text": [
     "Use: Each order's share of its region. All rows stay."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "share = clean[\"Revenue\"] / clean.groupby(\"Region\")[\"Revenue\"].transform(\"sum\")\nprint(share.round(2).tolist())",
      "status": "Run",
      "output": "[0.73, 0.43, 0.27, 1.0, 0.57]"
     }
    ]
   },
   {
    "title": "Running total and rank",
    "text": [
     "Use: Like SUM() OVER (ORDER BY) and DENSE_RANK()."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(clean.sort_values([\"OrderDate\", \"OrderID\"])[\"Revenue\"].cumsum().tolist())\nprint(clean[\"Revenue\"].rank(method=\"dense\", ascending=False).astype(int).tolist())",
      "status": "Run",
      "output": "[1600, 1750, 2350, 3150, 3350]\n[1, 5, 3, 2, 4]"
     }
    ]
   },
   {
    "title": "Row number per group",
    "text": [
     "Use: Like ROW_NUMBER() OVER (PARTITION BY Customer ORDER BY OrderDate)."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "ordered = clean.sort_values([\"OrderDate\", \"OrderID\"])\nordered[\"n\"] = ordered.groupby(\"Customer\").cumcount() + 1\nprint(ordered[[\"Customer\", \"OrderID\", \"n\"]])",
      "status": "Run",
      "output": "     Customer  OrderID  n\n0    Acme Ltd     1001  1\n1   Birch Ltd     1002  1\n2  Cobalt Ltd     1003  1\n3   Birch Ltd     1004  2\n4   Delta Ltd     1005  1"
     }
    ]
   },
   {
    "title": "Lag, growth and moving average",
    "text": [
     "Use: Like LAG. Compare each month with the month before."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "monthly = clean.groupby(clean[\"OrderDate\"].dt.to_period(\"M\"))[\"Revenue\"].sum().to_frame()\nmonthly[\"Prev\"] = monthly[\"Revenue\"].shift(1)\nmonthly[\"Growth\"] = monthly[\"Revenue\"].pct_change().round(2)\nmonthly[\"Avg3\"] = monthly[\"Revenue\"].rolling(3).mean()\nprint(monthly)",
      "status": "Run",
      "output": "           Revenue    Prev  Growth         Avg3\nOrderDate                                      \n2026-01       1750     NaN     NaN          NaN\n2026-02       1400  1750.0   -0.20          NaN\n2026-03        200  1400.0   -0.86  1116.666667"
     }
    ]
   },
   {
    "title": "Example: latest order per customer",
    "text": [
     "Use: The most common window task.",
     "This gives 1005 for Delta Ltd, because clean data has no order 1006. On raw data you get 1006."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "latest = (clean.sort_values([\"OrderDate\", \"OrderID\"])\n               .groupby(\"Customer\", as_index=False)\n               .tail(1))\nprint(sorted(latest[\"OrderID\"].tolist()))",
      "status": "Run",
      "output": "[1001, 1003, 1004, 1005]"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "07-merge-and-reshape",
  "title": "pandas: merge, concat, reshape",
  "lessons": "017",
  "intro": [
   "merge is JOIN. concat is UNION ALL. Check the row count after each merge."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Inner and left join",
    "text": [
     "Use: Add the segment to each order.",
     "Trap: pandas matches an empty key to an empty key. SQL does not. Drop or fill empty keys first."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "out = clean.merge(customers[[\"Customer\", \"Segment\"]], on=\"Customer\", how=\"left\")\nprint(len(out), out[\"Segment\"].tolist())\nprint(len(clean.merge(customers, on=\"Customer\", how=\"inner\")))",
      "status": "Run",
      "output": "5 ['SME', 'Corporate', 'SME', 'Corporate', 'Public']\n5"
     }
    ]
   },
   {
    "title": "Different key names",
    "text": [
     "Use: Join when the columns have different names."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "other = customers.rename(columns={\"Customer\": \"CustName\"})\nprint(len(clean.merge(other, left_on=\"Customer\", right_on=\"CustName\")))",
      "status": "Run",
      "output": "5"
     }
    ]
   },
   {
    "title": "validate",
    "text": [
     "Use: Stop when the lookup table has duplicate keys. This stops row multiplication."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "doubled = pd.concat([customers, customers.head(1)])\ntry:\n    clean.merge(doubled, on=\"Customer\", how=\"left\", validate=\"many_to_one\")\nexcept pd.errors.MergeError as error:\n    print(\"MergeError:\", str(error).splitlines()[0])",
      "status": "Run",
      "output": "MergeError: Merge keys are not unique in right dataset; not a many-to-one merge"
     }
    ]
   },
   {
    "title": "Anti-join",
    "text": [
     "Use: Find customers with no orders."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "m = customers.merge(clean[[\"Customer\"]], on=\"Customer\", how=\"left\", indicator=True)\nprint(m[m[\"_merge\"] == \"left_only\"][\"Customer\"].tolist())",
      "status": "Run",
      "output": "['Elm Ltd']"
     }
    ]
   },
   {
    "title": "Stack rows or columns",
    "text": [
     "Use: Add two years together."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(len(pd.concat([clean, clean], ignore_index=True)))\nprint(pd.concat([clean[\"OrderID\"], clean[\"Revenue\"]], axis=1).shape)",
      "status": "Run",
      "output": "10\n(5, 2)"
     }
    ]
   },
   {
    "title": "Unpivot and pivot",
    "text": [
     "Use: Month columns into rows, and back."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "wide = pd.DataFrame({\"Region\": [\"North\", \"South\"], \"Jan\": [10, 20], \"Feb\": [30, 40]})\nlong = wide.melt(id_vars=\"Region\", var_name=\"Month\", value_name=\"Revenue\")\nprint(long)\nprint(long.pivot(index=\"Region\", columns=\"Month\", values=\"Revenue\"))",
      "status": "Run",
      "output": "  Region Month  Revenue\n0  North   Jan       10\n1  South   Jan       20\n2  North   Feb       30\n3  South   Feb       40\nMonth   Feb  Jan\nRegion          \nNorth    30   10\nSouth    40   20"
     }
    ]
   },
   {
    "title": "Explode a list in one cell",
    "text": [
     "Use: Change \"a,b,c\" in one row into three rows."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "tags = pd.DataFrame({\"id\": [1], \"Tags\": [\"a,b,c\"]})\nprint(tags.assign(Tag=tags[\"Tags\"].str.split(\",\")).explode(\"Tag\")[[\"id\", \"Tag\"]])",
      "status": "Run",
      "output": "   id Tag\n0   1   a\n0   1   b\n0   1   c"
     }
    ]
   },
   {
    "title": "Flatten nested JSON",
    "text": [
     "Use: API data into a table."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "records = [{\"order_id\": 1, \"items\": [{\"sku\": \"A\", \"qty\": 2}, {\"sku\": \"B\", \"qty\": 1}]}]\nprint(pd.json_normalize(records, record_path=\"items\", meta=[\"order_id\"]))",
      "status": "Run",
      "output": "  sku  qty order_id\n0   A    2        1\n1   B    1        1"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "08-dates-and-times",
  "title": "Dates and times",
  "lessons": "008, 017",
  "intro": [
   "Use `.dt` on a date column. Store times in UTC. Change to local time only to display them."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})\nimport numpy as np",
  "entries": [
   {
    "title": "Parts of a date and period keys",
    "text": [
     "Use: Year, month, weekday and \"2026-01\"."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "d = df[\"OrderDate\"]\nprint(d.dt.year.iloc[0], d.dt.month.iloc[0], d.dt.day_name().iloc[0])\nprint(d.dt.strftime(\"%Y-%m\").iloc[0])",
      "status": "Run",
      "output": "2026 1 Monday\n2026-01"
     }
    ]
   },
   {
    "title": "Month start and month end",
    "text": [
     "Use: Like DATEFROMPARTS and EOMONTH."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "d = df[\"OrderDate\"]\nprint(d.dt.to_period(\"M\").dt.to_timestamp().iloc[0].date())\nprint((d + pd.offsets.MonthEnd(0)).iloc[0].date())",
      "status": "Run",
      "output": "2026-01-01\n2026-01-31"
     }
    ]
   },
   {
    "title": "Difference and add days",
    "text": [
     "Use: Days to ship. Payment due date.",
     "Trap: .dt.seconds drops whole days. Use .dt.total_seconds()."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "ship = df[\"OrderDate\"] + pd.Timedelta(days=2)\nprint((ship - df[\"OrderDate\"]).dt.days.iloc[0])\nprint((df[\"OrderDate\"] + pd.Timedelta(days=30)).iloc[0].date())",
      "status": "Run",
      "output": "2\n2026-02-04"
     }
    ]
   },
   {
    "title": "Working days (NETWORKDAYS)",
    "text": [
     "Use: Count working days, both ends included.",
     "Trap: busday_count leaves out the end date. Add 1 day. Give it the holidays."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "start, end = np.datetime64(\"2026-04-01\"), np.datetime64(\"2026-04-10\")\nholidays = [\"2026-04-03\", \"2026-04-06\"]          # Good Friday, Easter Monday\nprint(np.busday_count(start, end + 1, holidays=holidays))",
      "status": "Run",
      "output": "6"
     }
    ]
   },
   {
    "title": "Calendar and resample",
    "text": [
     "Use: Make a date table. Weekly totals with empty weeks as 0."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(len(pd.date_range(\"2026-01-01\", \"2026-12-31\", freq=\"D\")))\nprint(clean.set_index(\"OrderDate\").resample(\"W\")[\"Revenue\"].sum().head(4))",
      "status": "Run",
      "output": "365\nOrderDate\n2026-01-11    1750\n2026-01-18       0\n2026-01-25       0\n2026-02-01       0\nFreq: W-SUN, Name: Revenue, dtype: int64"
     }
    ]
   },
   {
    "title": "Now and today",
    "text": [
     "Use: Record a load time."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(pd.Timestamp.now(tz=\"UTC\"))\nprint(pd.Timestamp.today().normalize())",
      "status": "Run. Output changes each time",
      "output": ""
     }
    ]
   },
   {
    "title": "UTC to UK time",
    "text": [
     "Use: Show UTC times with British Summer Time."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "ts = pd.Series(pd.to_datetime([\"2026-01-15 12:00\", \"2026-07-15 12:00\"]))\nprint(ts.dt.tz_localize(\"UTC\").dt.tz_convert(\"Europe/London\"))",
      "status": "Run",
      "output": "0   2026-01-15 12:00:00+00:00\n1   2026-07-15 13:00:00+01:00\ndtype: datetime64[us, Europe/London]"
     }
    ]
   },
   {
    "title": "Last N days",
    "text": [
     "Use: Orders in the 30 days up to a date. Give the date, so a rerun gives the same rows."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "as_of = pd.Timestamp(\"2026-03-05\")\nprint(df[(df[\"OrderDate\"] > as_of - pd.Timedelta(days=30)) & (df[\"OrderDate\"] <= as_of)][\"OrderID\"].tolist())",
      "status": "Run",
      "output": "[1003, 1004, 1005, 1006]"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "09-sql-server",
  "title": "Python and SQL Server",
  "lessons": "064 [HOME]",
  "intro": [
   "Use SQLAlchemy with pandas. Use pyodbc for bulk inserts and procedures. The ODBC Driver for SQL Server needs admin rights to install.",
   "[HOME] Creating, loading or truncating permanent tables belongs on your own SQL Server, never a work server.",
   "Where a snippet says \"stand-in\", SQLite takes the place of SQL Server so that you can run it. That proves the Python, not the T-SQL."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})\nfrom sqlalchemy import create_engine, event, text\n\nengine = create_engine(\"sqlite://\")                    # stand-in for SQL Server\n\n@event.listens_for(engine, \"connect\")\ndef add_schema(connection, record):\n    connection.execute(\"ATTACH ':memory:' AS stg\")\n\nclean.to_sql(\"Sales\", engine, schema=\"stg\", index=False)",
  "entries": [
   {
    "title": "Create an engine for SQL Server",
    "text": [
     "Use: Windows authentication. This line makes no connection yet. Change MYSERVER and SalesDW.",
     "Trap: Driver 18 checks the server certificate. TrustServerCertificate=yes turns that check off. Use it on a home lab only."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "url = (\"mssql+pyodbc://@MYSERVER/SalesDW?driver=ODBC+Driver+18+for+SQL+Server\"\n       \"&trusted_connection=yes\")\nmssql = create_engine(url, fast_executemany=True)",
      "status": "Not run: needs pyodbc and the ODBC driver for SQL Server",
      "output": ""
     }
    ]
   },
   {
    "title": "Read a query",
    "text": [
     "Use: SQL result into a DataFrame. Stand-in."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(pd.read_sql(\"SELECT Region, Revenue FROM stg.Sales WHERE Region = 'North'\", engine))",
      "status": "Run",
      "output": "  Region  Revenue\n0  North     1600\n1  North      600"
     }
    ]
   },
   {
    "title": "Parameters",
    "text": [
     "Use: Pass values safely. This stops SQL injection. Stand-in."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "query = text(\"SELECT OrderID FROM stg.Sales WHERE Revenue >= :minimum ORDER BY OrderID\")\nprint(pd.read_sql(query, engine, params={\"minimum\": 600})[\"OrderID\"].tolist())",
      "status": "Run",
      "output": "[1001, 1003, 1004]"
     }
    ]
   },
   {
    "title": "Read in chunks",
    "text": [
     "Use: A large table with little memory. Stand-in."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "for chunk in pd.read_sql(\"SELECT * FROM stg.Sales\", engine, chunksize=2):\n    print(len(chunk))",
      "status": "Run",
      "output": "2\n2\n1"
     }
    ]
   },
   {
    "title": "Reload a staging table in one transaction",
    "text": [
     "Use: Empty and load together. If one step fails, both are undone. Stand-in."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "with engine.begin() as conn:\n    conn.execute(text(\"DELETE FROM stg.Sales\"))\n    clean.to_sql(\"Sales\", conn, schema=\"stg\", if_exists=\"append\", index=False)\nprint(pd.read_sql(\"SELECT COUNT(*) AS n FROM stg.Sales\", engine)[\"n\"].iloc[0], \"rows\")",
      "status": "Run",
      "output": "5 rows"
     }
    ]
   },
   {
    "title": "Call a stored procedure",
    "text": [
     "Use: Move data from staging to the target with T-SQL. Needs SQL Server and the procedure."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "with mssql.begin() as conn:\n    conn.execute(text(\"EXEC etl.usp_LoadSales @LoadDate = :d\"), {\"d\": \"2026-03-02\"})",
      "status": "Not run: needs SQL Server with the procedure etl.usp_LoadSales",
      "output": ""
     }
    ]
   },
   {
    "title": "[WORK] Load rows into a temporary table",
    "text": [
     "Use: No admin rights and no permanent table. The temp table lives while the connection is open.",
     "Caution: never put a password in code. Read the connection string from an environment variable. Add .env to .gitignore."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import pyodbc\n\nconnection = pyodbc.connect(\"DRIVER={ODBC Driver 18 for SQL Server};SERVER=MYSERVER;\"\n                            \"DATABASE=SalesDW;Trusted_Connection=yes\")\ncursor = connection.cursor()\ncursor.execute(\"CREATE TABLE #Sales (OrderID int, Qty int)\")\ncursor.fast_executemany = True\ncursor.executemany(\"INSERT INTO #Sales VALUES (?, ?)\", [(1001, 2), (1002, 10)])\nprint(cursor.execute(\"SELECT SUM(Qty) FROM #Sales\").fetchval())\nconnection.close()",
      "status": "Not run: needs SQL Server",
      "output": ""
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "10-apis-and-json",
  "title": "APIs and JSON",
  "lessons": "014",
  "intro": [
   "Many sources are APIs that return JSON. Always set a timeout and check the status code.",
   "The setup starts a small practice API on your own computer."
  ],
  "setup": "import json, threading, time\nfrom http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\nfrom urllib.parse import urlparse, parse_qs\nimport requests, pandas as pd\n\nORDERS = [{\"id\": 1001, \"customer\": {\"name\": \"Acme\"}}, {\"id\": 1002, \"customer\": {}}, {\"id\": 1003}]\n\nclass Api(BaseHTTPRequestHandler):\n    calls = 0\n    def send(self, code, body, headers=()):\n        data = json.dumps(body).encode()\n        self.send_response(code)\n        for key, value in headers:\n            self.send_header(key, value)\n        self.send_header(\"Content-Length\", str(len(data)))\n        self.end_headers()\n        self.wfile.write(data)\n    def do_GET(self):\n        Api.calls += 1\n        q = parse_qs(urlparse(self.path).query)\n        if self.path.startswith(\"/missing\"):\n            return self.send(404, {})\n        if Api.calls == 2 and \"page\" in q:                 # one rate-limit answer\n            return self.send(429, {}, [(\"Retry-After\", \"1\")])\n        page, size = int(q.get(\"page\", [1])[0]), int(q.get(\"page_size\", [500])[0])\n        self.send(200, {\"results\": ORDERS[(page - 1) * size: page * size]})\n    def do_POST(self):\n        body = json.loads(self.rfile.read(int(self.headers[\"Content-Length\"])))\n        self.send(201, {\"received\": body})\n    def log_message(self, *args):\n        pass\n\nserver = ThreadingHTTPServer((\"127.0.0.1\", 0), Api)\nthreading.Thread(target=server.serve_forever, daemon=True).start()\nurl = f\"http://127.0.0.1:{server.server_port}/orders\"",
  "entries": [
   {
    "title": "GET, check, read",
    "text": [
     "Use: Get data. Stop with an error on a 4xx or 5xx answer."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "r = requests.get(url, params={\"date\": \"2026-03-02\"}, timeout=30)\nr.raise_for_status()\nprint(r.status_code, len(r.json()[\"results\"]))\ntry:\n    requests.get(url.replace(\"orders\", \"missing\"), timeout=30).raise_for_status()\nexcept requests.HTTPError as error:\n    print(\"HTTPError\", error.response.status_code)",
      "status": "Run",
      "output": "200 3\nHTTPError 404"
     }
    ]
   },
   {
    "title": "Token and POST",
    "text": [
     "Use: Send a token in a header. Send data as JSON."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "token = \"practice-token\"          # in real code, read it from an environment variable\nr = requests.post(url, json={\"orderId\": 1001}, timeout=30,\n                  headers={\"Authorization\": f\"Bearer {token}\"})\nprint(r.status_code, r.json())",
      "status": "Run",
      "output": "201 {'received': {'orderId': 1001}}"
     }
    ]
   },
   {
    "title": "Nested values and flatten",
    "text": [
     "Use: Read a key that can be missing."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "data = requests.get(url, timeout=30).json()[\"results\"]\nprint([row.get(\"customer\", {}).get(\"name\") for row in data])\nprint(pd.json_normalize(data))",
      "status": "Run",
      "output": "['Acme', None, None]\n     id customer.name\n0  1001          Acme\n1  1002           NaN\n2  1003           NaN"
     }
    ]
   },
   {
    "title": "Example: read all pages, with a limit on retries",
    "text": [
     "Use: Session reuses the connection. Wait when the API says too many requests (429)."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def fetch_all(url, max_retries=5):\n    rows, page, retries = [], 1, 0\n    with requests.Session() as session:\n        while True:\n            r = session.get(url, params={\"page\": page, \"page_size\": 2}, timeout=30)\n            if r.status_code == 429 and retries < max_retries:\n                retries += 1\n                time.sleep(int(r.headers.get(\"Retry-After\", 5)))\n                continue\n            r.raise_for_status()\n            batch = r.json()[\"results\"]\n            if not batch:\n                return pd.json_normalize(rows)\n            rows.extend(batch)\n            page, retries = page + 1, 0\n\nprint(fetch_all(url)[\"id\"].tolist())",
      "status": "Run",
      "output": "[1001, 1002, 1003]"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "11-errors-logging-config",
  "title": "Errors, logging and settings",
  "lessons": "015, 016",
  "intro": [
   "A pipeline runs when nobody watches it. It must log what it did, fail clearly and read settings from outside the code."
  ],
  "setup": "import argparse, logging, os, sys, time\nlogging.basicConfig(level=logging.INFO, format=\"%(levelname)s %(message)s\", stream=sys.stdout)\nlog = logging.getLogger(\"sales_etl\")",
  "entries": [
   {
    "title": "try, except, finally, raise",
    "text": [
     "Use: Catch only the errors you expect. Do not use a bare except."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "try:\n    open(\"no_such_file.csv\", encoding=\"utf-8\")\nexcept FileNotFoundError as error:\n    log.warning(\"No file: %s\", error.filename)\nfinally:\n    print(\"finally always runs\")\n\ntry:\n    columns = [\"a\", \"b\"]\n    if len(columns) != 7:\n        raise ValueError(f\"Expected 7 columns, got {len(columns)}\")\nexcept (ValueError, KeyError) as error:\n    print(error)",
      "status": "Run",
      "output": "WARNING No file: no_such_file.csv\nfinally always runs\nExpected 7 columns, got 2"
     }
    ]
   },
   {
    "title": "Your own exception",
    "text": [
     "Use: Separate bad data from broken code."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "class DataQualityError(Exception):\n    pass\n\ntry:\n    raise DataQualityError(\"negative quantity in order 1002\")\nexcept DataQualityError as error:\n    log.error(\"%s\", error)",
      "status": "Run",
      "output": "ERROR negative quantity in order 1002"
     }
    ]
   },
   {
    "title": "Log to a file",
    "text": [
     "Use: Keep a history of each run."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "handler = logging.FileHandler(\"etl.log\", encoding=\"utf-8\")\nlog.addHandler(handler)\nlog.info(\"Loaded %d rows\", 5)\nhandler.close()\nprint(open(\"etl.log\", encoding=\"utf-8\").read().strip())",
      "status": "Run",
      "output": "INFO Loaded 5 rows\nLoaded 5 rows"
     }
    ]
   },
   {
    "title": "Settings from the environment and .env",
    "text": [
     "Use: Keep secrets and settings out of the code. Needs python-dotenv."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "from pathlib import Path\nfrom dotenv import load_dotenv\n\nPath(\".env\").write_text(\"BATCH_SIZE=500\\n\", encoding=\"utf-8\")\nos.environ.pop(\"BATCH_SIZE\", None)\nprint(os.getenv(\"BATCH_SIZE\", \"10000\"))\nload_dotenv(\".env\")\nprint(os.getenv(\"BATCH_SIZE\", \"10000\"))",
      "status": "Run",
      "output": "10000\n500"
     }
    ]
   },
   {
    "title": "Command-line options",
    "text": [
     "Use: Run python load.py --date 2026-03-02. With no --date, use today."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "from datetime import date\n\nparser = argparse.ArgumentParser()\nparser.add_argument(\"--date\", type=date.fromisoformat, default=date.today())\nargs = parser.parse_args([\"--date\", \"2026-03-02\"])      # in a real script: parse_args()\nprint(args.date)",
      "status": "Run",
      "output": "2026-03-02"
     }
    ]
   },
   {
    "title": "Retry a network call",
    "text": [
     "Use: Try 3 times, wait longer each time, then fail. requests has its own ConnectionError.",
     "Trap: \"except ConnectionError\" (the built-in) does not catch the error from requests."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import requests\n\ndef get_with_retry(url, attempts=3):\n    for attempt in range(attempts):\n        try:\n            return requests.get(url, timeout=5)\n        except requests.exceptions.ConnectionError:\n            log.warning(\"attempt %d failed\", attempt + 1)\n            if attempt == attempts - 1:\n                raise\n            time.sleep(2 ** attempt)\n\ntry:\n    get_with_retry(\"http://127.0.0.1:1/\")\nexcept requests.exceptions.ConnectionError:\n    print(\"gave up\")",
      "status": "Run",
      "output": "WARNING attempt 1 failed\nWARNING attempt 2 failed\nWARNING attempt 3 failed\ngave up"
     }
    ]
   },
   {
    "title": "Example: pipeline entry point",
    "text": [
     "Use: Exit code 0 means success. Another code tells the scheduler it failed."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def run_load(day):\n    return 5\n\ndef main(argv):\n    parser = argparse.ArgumentParser()\n    parser.add_argument(\"--date\", required=True)\n    args = parser.parse_args(argv)\n    try:\n        rows = run_load(args.date)\n        log.info(\"Load OK for %s: %d rows\", args.date, rows)\n        return 0\n    except Exception:\n        log.exception(\"Load FAILED for %s\", args.date)\n        return 1\n\nprint(\"exit code\", main([\"--date\", \"2026-03-02\"]))     # in a real script: sys.exit(main(sys.argv[1:]))",
      "status": "Run",
      "output": "INFO Load OK for 2026-03-02: 5 rows\nexit code 0"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "12-testing-and-quality",
  "title": "Testing and data quality",
  "lessons": "015, 066",
  "intro": [
   "Test the code with pytest. Check the data after each step. In pipelines use raise, because python -O removes assert."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Checks that stop a pipeline",
    "text": [
     "Use: Unique key, no empty values, sensible range, known values, columns, row count."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def check(table, expected_rows):\n    problems = []\n    if not table[\"OrderID\"].is_unique:\n        problems.append(\"duplicate OrderID\")\n    if table[\"Customer\"].isna().any():\n        problems.append(\"empty customer\")\n    if not table[\"Qty\"].between(1, 1000).all():\n        problems.append(\"Qty out of range\")\n    if set(table[\"Region\"]) - {\"North\", \"South\", \"East\", \"West\"}:\n        problems.append(\"unknown region\")\n    if list(table.columns)[:3] != [\"OrderID\", \"OrderDate\", \"Customer\"]:\n        problems.append(\"layout changed\")\n    if len(table) != expected_rows:\n        problems.append(\"rows lost or added\")\n    if problems:\n        raise ValueError(\", \".join(problems))\n    return \"ok\"\n\nrejected = 1\nprint(check(clean, expected_rows=len(df) - rejected))\ntry:\n    check(df.assign(Qty=0), expected_rows=5)\nexcept ValueError as error:\n    print(\"stopped:\", error)",
      "status": "Run",
      "output": "ok\nstopped: Qty out of range, rows lost or added"
     }
    ]
   },
   {
    "title": "A pytest file with a fixture",
    "text": [
     "Use: The same small data in many tests. Save as test_clean.py, then run pytest."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "from pathlib import Path\nimport subprocess, sys, textwrap\n\nPath(\"test_clean.py\").write_text(textwrap.dedent('''\n    import pandas as pd\n    import pytest\n\n    def dedupe(raw):\n        names = raw.assign(Customer=raw[\"Customer\"].str.strip().str.title())\n        return names.drop_duplicates().reset_index(drop=True)\n\n    @pytest.fixture\n    def raw():\n        return pd.DataFrame({\"Customer\": [\" acme ltd \", \"Delta Ltd\", \"Delta Ltd\"]})\n\n    def test_trims_and_dedupes(raw):\n        expected = pd.DataFrame({\"Customer\": [\"Acme Ltd\", \"Delta Ltd\"]})\n        pd.testing.assert_frame_equal(dedupe(raw), expected)\n'''), encoding=\"utf-8\")\nrun = subprocess.run([sys.executable, \"-m\", \"pytest\", \"-q\", \"-p\", \"no:cacheprovider\", \"test_clean.py\"],\n                     capture_output=True, text=True)\nprint(run.stdout.strip().splitlines()[-1].split(\" in \")[0])",
      "status": "Run",
      "output": "1 passed"
     }
    ]
   },
   {
    "title": "Data contracts as code",
    "text": [
     "Use: For large projects. Libraries: pandera, Great Expectations."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import pandera.pandas as pa\n\nschema = pa.DataFrameSchema({\n    \"OrderID\": pa.Column(int, unique=True),\n    \"Qty\": pa.Column(int, pa.Check.gt(0)),\n})\nprint(len(schema.validate(clean)), \"rows pass\")",
      "status": "Run",
      "output": "5 rows pass"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "13-performance",
  "title": "Performance and scale",
  "lessons": "none yet",
  "intro": [
   "Measure before and after. pandas holds all data in memory.",
   "Rule of thumb, not a limit: under about 1 GB use pandas. Larger on one machine, try DuckDB or Polars. Larger still, consider Spark."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Work on whole columns",
    "text": [
     "Use: Much faster than a loop or apply."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "df[\"Revenue\"] = df[\"Qty\"] * df[\"UnitPrice\"]\nprint(df[\"Revenue\"].sum())",
      "status": "Run",
      "output": "3550"
     }
    ]
   },
   {
    "title": "Use less memory",
    "text": [
     "Use: Category for few distinct values. Smaller number types."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(df[\"Region\"].astype(\"category\").dtype.name)\nprint(pd.to_numeric(df[\"Qty\"], downcast=\"integer\").dtype)",
      "status": "Run",
      "output": "category\nint8"
     }
    ]
   },
   {
    "title": "Read less, read in parts, read faster",
    "text": [
     "Use: Load only the columns you need. Process a big file in chunks. Try the pyarrow engine."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(pd.read_csv(\"sales_practice.csv\", usecols=[\"OrderID\", \"Qty\"]).shape)\nprint(sum(len(chunk) for chunk in pd.read_csv(\"sales_practice.csv\", chunksize=4)))\nprint(pd.read_csv(\"sales_practice.csv\", engine=\"pyarrow\", dtype_backend=\"pyarrow\")[\"Qty\"].dtype)",
      "status": "Run",
      "output": "(6, 2)\n6\nint64[pyarrow]"
     }
    ]
   },
   {
    "title": "Parquet with partitions",
    "text": [
     "Use: Compressed, typed files. One folder per region."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "from pathlib import Path\ndf.to_parquet(\"lake\", partition_cols=[\"Region\"])\nprint(sorted(p.name for p in Path(\"lake\").iterdir()))",
      "status": "Run",
      "output": "['Region=East', 'Region=North', 'Region=South']"
     }
    ]
   },
   {
    "title": "DuckDB on files",
    "text": [
     "Use: SQL on files with no database server."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import duckdb\nfrom pathlib import Path\nPath(\"sales\").mkdir(exist_ok=True)\ndf.to_parquet(\"sales/part1.parquet\", index=False)\nprint(duckdb.sql(\"SELECT Region, SUM(Qty*UnitPrice) AS Revenue \"\n                 \"FROM 'sales/*.parquet' GROUP BY Region ORDER BY Region\").df())",
      "status": "Run",
      "output": "  Region  Revenue\n0   East    800.0\n1  North   2200.0\n2  South    550.0"
     }
    ]
   },
   {
    "title": "Polars",
    "text": [
     "Use: A fast DataFrame library that uses all CPU cores."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import polars as pl\ndf.to_parquet(\"s.parquet\", index=False)\nprint(pl.scan_parquet(\"s.parquet\").group_by(\"Region\").agg(pl.col(\"Qty\").sum()).sort(\"Region\").collect())",
      "status": "Run",
      "output": "shape: (3, 2)\n┌────────┬─────┐\n│ Region ┆ Qty │\n│ ---    ┆ --- │\n│ str    ┆ i64 │\n╞════════╪═════╡\n│ East   ┆ 1   │\n│ North  ┆ 5   │\n│ South  ┆ 20  │\n└────────┴─────┘"
     }
    ]
   },
   {
    "title": "PySpark",
    "text": [
     "Use: Data too large for one machine. Needs Java. [HOME] only."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "from pyspark.sql import SparkSession\nspark = SparkSession.builder.master(\"local[1]\").config(\"spark.ui.enabled\", \"false\").getOrCreate()\ndf.to_parquet(\"s.parquet\", index=False, coerce_timestamps=\"us\")\nspark.read.parquet(\"s.parquet\").groupBy(\"Region\").sum(\"Qty\").orderBy(\"Region\").show()\nspark.stop()",
      "status": "Run",
      "output": "+------+--------+\n|Region|sum(Qty)|\n+------+--------+\n|  East|       1|\n| North|       5|\n| South|      20|\n+------+--------+"
     }
    ]
   },
   {
    "title": "Time a line",
    "text": [
     "Use: In Jupyter, write %timeit before a line. In a script, use timeit."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "import timeit\nprint(timeit.timeit(lambda: df.groupby(\"Region\")[\"Qty\"].sum(), number=100), \"seconds for 100 runs\")",
      "status": "Run. Output changes each time",
      "output": ""
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "14-projects-git-schedule",
  "title": "Projects, Git and scheduling",
  "lessons": "065, 016",
  "intro": [
   "Write code that another person can run, read and change."
  ],
  "setup": "",
  "entries": [
   {
    "title": "Folder layout",
    "text": [
     "Use: One layout for each pipeline."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "sales-etl/\n  etl/__init__.py  extract.py  clean.py  load.py  main.py\n  tests/test_clean.py\n  .env.example      (setting names only, no secrets)\n  .gitignore        (includes .env and .venv)\n  requirements.txt\n  README.md",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Virtual environment",
    "text": [
     "Use: Packages per project."
    ],
    "blocks": [
     {
      "lang": "bash",
      "code": "python -m venv .venv\n.venv\\Scripts\\activate          # Windows\nsource .venv/bin/activate       # macOS or Linux\npip install -r requirements.txt\npip freeze > requirements.txt",
      "status": "Not run: installs from the internet; activate line differs by system",
      "output": ""
     }
    ]
   },
   {
    "title": "Git: commit and branch",
    "text": [
     "Use: Keep a history of each change. Work on a branch.",
     "Check `git status` before `git add .` so that you never commit secrets or data."
    ],
    "blocks": [
     {
      "lang": "bash",
      "code": "git init -q -b main demo && cd demo\ngit config user.email \"student@example.com\"\ngit config user.name \"Student\"\necho \"print('hello')\" > load.py\ngit add load.py && git commit -q -m \"Add load script\"\ngit switch -q -c feature/dedupe\necho \"# dedupe\" >> load.py\ngit commit -q -am \"Add dedupe step\"\ngit log --format=%s\ngit branch --show-current",
      "status": "Run",
      "output": "Add dedupe step\nAdd load script\nfeature/dedupe"
     }
    ]
   },
   {
    "title": "ruff: lint and format",
    "text": [
     "Use: Find errors and keep one style."
    ],
    "blocks": [
     {
      "lang": "bash",
      "code": "printf 'import os\\nx=1\\n' > bad.py\nruff check --no-cache --output-format concise bad.py || true\nruff format --no-cache bad.py\ncat bad.py",
      "status": "Run",
      "output": "bad.py:1:1: I001 [*] Import block is un-sorted or un-formatted\nbad.py:1:8: F401 [*] `os` imported but unused\nFound 2 errors.\n[*] 2 fixable with `--fix`.\n1 file reformatted\nimport os\n\nx = 1"
     }
    ]
   },
   {
    "title": "Run as a module",
    "text": [
     "Use: Run from the project root."
    ],
    "blocks": [
     {
      "lang": "bash",
      "code": "mkdir -p etl && echo \"\" > etl/__init__.py\necho \"print('running')\" > etl/main.py\npython -m etl.main --date 2026-03-02",
      "status": "Run",
      "output": "running"
     }
    ]
   },
   {
    "title": "Schedule a daily run",
    "text": [
     "Use: Windows Task Scheduler or cron. Give --date a default of today in the code.",
     "For many dependent jobs use an orchestrator: Airflow, Dagster, Prefect or Azure Data Factory."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Windows action:  C:\\sales-etl\\.venv\\Scripts\\python.exe -m etl.main      (Start in: C:\\sales-etl)\ncron, 02:00:     0 2 * * * cd /opt/sales-etl && .venv/bin/python -m etl.main",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Docker",
    "text": [
     "Use: The same environment on each machine."
    ],
    "blocks": [
     {
      "lang": "bash",
      "code": "docker build -t sales-etl .\ndocker run --rm sales-etl",
      "status": "Not run: needs a Dockerfile and a Docker service",
      "output": ""
     }
    ]
   }
  ]
 },
 {
  "id": "15-analytics-thinking",
  "title": "Think before you build",
  "lessons": "027",
  "intro": [
   "Answer these before you write code."
  ],
  "setup": "",
  "entries": [
   {
    "title": "Five questions",
    "text": [
     "Use: Agree the meaning first."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "What decision will this support?   \"Do we need more evening staff?\"\nWhat is the grain?                 One row per ED attendance.\nWhat is the key?                   attendance_id  (you can test that it is unique)\nWhat is the metric rule?           Within 4 hours / all valid attendances.\nWhat must it agree with?           The row count of the source files.",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Layers",
    "text": [
     "Use: Each layer reads only from the layer before it."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "raw           raw.sales             source data, never changed\nstaging       stg_shop__orders      rename, cast, trim; one per source table\nintermediate  int_orders_joined     joins that more than one mart needs\nmart          fct_orders, dim_customer   facts and dimensions for reports",
      "status": "",
      "output": ""
     }
    ]
   }
  ]
 },
 {
  "id": "16-analytical-sql",
  "title": "Analytical SQL in DuckDB",
  "lessons": "018, 019, 020, 021",
  "intro": [
   "This is DuckDB SQL, not T-SQL. It runs on a DataFrame, a CSV or a Parquet file."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})\nimport duckdb",
  "entries": [
   {
    "title": "Query a DataFrame",
    "text": [
     "Use: Move between SQL and pandas."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(duckdb.sql(\"SELECT Region, COUNT(*) AS n FROM df GROUP BY Region ORDER BY Region\").df())",
      "status": "Run",
      "output": "  Region  n\n0   East  1\n1  North  2\n2  South  3"
     }
    ]
   },
   {
    "title": "CTE, CASE and conditional count",
    "text": [
     "Use: Name each step. Count many things in one pass.",
     "T-SQL has no FILTER. Use SUM(CASE WHEN ... THEN 1 ELSE 0 END)."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(duckdb.sql(\"\"\"\n    WITH sized AS (\n        SELECT Region, CASE WHEN Qty >= 5 THEN 'Bulk' ELSE 'Small' END AS size FROM df\n    )\n    SELECT COUNT(*) FILTER (WHERE size = 'Bulk') AS bulk,\n           COUNT(*) FILTER (WHERE Region = 'North') AS north\n    FROM sized\n\"\"\").df())",
      "status": "Run",
      "output": "   bulk  north\n0     3      2"
     }
    ]
   },
   {
    "title": "QUALIFY: latest order per customer",
    "text": [
     "Use: Filter on a window result. T-SQL needs a CTE.",
     "Always end the window ORDER BY with a unique column. Without it, equal dates can change order between runs."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(duckdb.sql(\"\"\"\n    SELECT trim(Customer) AS Customer, OrderID\n    FROM df\n    QUALIFY row_number() OVER (PARTITION BY trim(Customer) ORDER BY OrderDate DESC, OrderID DESC) = 1\n    ORDER BY OrderID\n\"\"\").df())",
      "status": "Run",
      "output": "     Customer  OrderID\n0    acme ltd     1001\n1  Cobalt Ltd     1003\n2   Birch Ltd     1004\n3   Delta Ltd     1006"
     }
    ]
   },
   {
    "title": "LAG and running total",
    "text": [
     "Use: The date before. A total that grows row by row."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(duckdb.sql(\"\"\"\n    SELECT OrderID,\n           lag(OrderDate) OVER (PARTITION BY Customer ORDER BY OrderDate, OrderID) AS before,\n           sum(Qty * UnitPrice) OVER (ORDER BY OrderDate, OrderID) AS running\n    FROM df ORDER BY OrderID\n\"\"\").df())",
      "status": "Run",
      "output": "   OrderID     before  running\n0     1001        NaT   1600.0\n1     1002        NaT   1750.0\n2     1003        NaT   2350.0\n3     1004 2026-01-09   3150.0\n4     1005        NaT   3350.0\n5     1006 2026-03-02   3550.0"
     }
    ]
   },
   {
    "title": "Safe divide and EXCEPT",
    "text": [
     "Use: NULL, not an error, on divide by 0. Prove that a change did not alter a result.",
     "EXCEPT works one way and ignores repeats. Check both directions and the row counts."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "print(duckdb.sql(\"SELECT 10 / nullif(0, 0) AS safe\").fetchall())\nprint(duckdb.sql(\"SELECT OrderID FROM df EXCEPT SELECT OrderID FROM clean\").fetchall())",
      "status": "Run",
      "output": "[(None,)]\n[(1006,)]"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "17-dimensional-modelling",
  "title": "Dimensional modelling",
  "lessons": "027, 028, 029",
  "intro": [
   "A star schema has a fact table in the centre and dimensions around it."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "Terms",
    "text": [
     "Use: The words and the rule for each."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Fact table          events and numbers; many rows\nDimension           words that describe the event; one row per thing\nSurrogate key       your own number; a source key can change\nUnknown member      key -1; facts with no match point here, so none are lost\nAdditive measure    revenue: you can sum it across all dimensions\nNot additive        percentage, distinct count: calculate again at each level\nDate dimension      one row per day, with month, weekday, bank holiday\nSCD type 1          overwrite; history is not needed\nSCD type 2          add a row with dates; reports need the value at that time\nFan-out             1 order joins 3 notes and repeats the amount; aggregate first",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Example: fact table with an unknown member",
    "text": [
     "Use: Keep every order, even with no matching customer."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "known = customers[customers[\"Customer\"].isin([\"Birch Ltd\", \"Cobalt Ltd\"])][[\"Customer\", \"Segment\"]]\ndim = known.sort_values(\"Customer\").reset_index(drop=True)\ndim.insert(0, \"customer_key\", dim.index + 1)\nunknown = pd.DataFrame({\"customer_key\": [-1], \"Customer\": [\"Unknown\"], \"Segment\": [\"Unknown\"]})\ndim = pd.concat([unknown, dim], ignore_index=True)\n\nfact = clean.merge(dim[[\"customer_key\", \"Customer\"]], on=\"Customer\", how=\"left\",\n                   validate=\"many_to_one\")\nfact[\"customer_key\"] = fact[\"customer_key\"].fillna(-1).astype(int)\nif len(fact) != len(clean):\n    raise ValueError(\"the join changed the row count\")\nprint(fact[\"customer_key\"].tolist())",
      "status": "Run",
      "output": "[-1, 1, 2, 1, -1]"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "18-time-patterns",
  "title": "Time patterns",
  "lessons": "022, 028",
  "intro": [
   "Four patterns solve many reporting questions."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})",
  "entries": [
   {
    "title": "As-of join: what was true when it happened",
    "text": [
     "Use: The list price on the day of each order."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "prices = pd.DataFrame({\n    \"Product\": [\"Laptop\", \"Laptop\"],\n    \"valid_from\": pd.to_datetime([\"2026-01-01\", \"2026-02-01\"]).astype(clean[\"OrderDate\"].dtype),\n    \"list_price\": [820, 790],\n})\nlaptops = clean[clean[\"Product\"] == \"Laptop\"].sort_values(\"OrderDate\")\npriced = pd.merge_asof(laptops, prices.sort_values(\"valid_from\"),\n                       left_on=\"OrderDate\", right_on=\"valid_from\", by=\"Product\")\nprint(priced[[\"OrderID\", \"list_price\"]])",
      "status": "Run",
      "output": "   OrderID  list_price\n0     1001         820\n1     1004         790"
     }
    ]
   },
   {
    "title": "Date spine: also the days with nothing",
    "text": [
     "Use: Show each day in March."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "spine = pd.DataFrame({\"OrderDate\": pd.date_range(\"2026-03-01\", \"2026-03-31\")})\ndaily = clean.groupby(\"OrderDate\", as_index=False).agg(Orders=(\"OrderID\", \"count\"))\nmarch = spine.merge(daily, on=\"OrderDate\", how=\"left\").fillna({\"Orders\": 0})\nprint(len(march), int(march[\"Orders\"].sum()))",
      "status": "Run",
      "output": "31 1"
     }
    ]
   },
   {
    "title": "Snapshot: what was open on a date",
    "text": [
     "Use: Started on or before the date, and not yet ended."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "spells = pd.DataFrame({\"id\": [1, 2, 3],\n                       \"start\": pd.to_datetime([\"2026-01-01\", \"2026-01-10\", \"2026-02-01\"]),\n                       \"end\": pd.to_datetime([\"2026-01-05\", None, None])})\non = pd.Timestamp(\"2026-01-31\")\nprint(spells[(spells[\"start\"] <= on) & (spells[\"end\"].isna() | (spells[\"end\"] > on))][\"id\"].tolist())",
      "status": "Run",
      "output": "[2]"
     }
    ]
   },
   {
    "title": "Next event: did it happen again within N days",
    "text": [
     "Use: Days to the next order of the same customer.",
     "Trap: recent events have not had time for a next event. Leave them out of a rate, or the rate looks too low."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "s = clean.sort_values([\"Customer\", \"OrderDate\", \"OrderID\"]).copy()\ns[\"next\"] = s.groupby(\"Customer\")[\"OrderDate\"].shift(-1)\ns[\"days\"] = (s[\"next\"] - s[\"OrderDate\"]).dt.days\nprint(s[[\"Customer\", \"OrderID\", \"days\"]])",
      "status": "Run",
      "output": "     Customer  OrderID  days\n0    Acme Ltd     1001   NaN\n1   Birch Ltd     1002  42.0\n3   Birch Ltd     1004   NaN\n2  Cobalt Ltd     1003   NaN\n4   Delta Ltd     1005   NaN"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "19-dbt",
  "title": "dbt",
  "lessons": "none yet",
  "intro": [
   "dbt runs your SELECT statements in the right order, tests them and documents them.",
   "Tested on 1 January 2027 with dbt Core 1.12.8 and dbt-duckdb 1.12.0. dbt Core 2.0 was announced on 1 June 2026 and changes behaviour: https://docs.getdbt.com/blog/dbt-core-v2-is-here",
   "Check your team's version before you copy a command."
  ],
  "setup": "",
  "entries": [
   {
    "title": "A model with tests",
    "text": [
     "Use: models/fct_orders.sql. The filter reads the last 3 days again to catch late rows. unique_key stops repeats.",
     "The interval line is DuckDB SQL. On SQL Server use dateadd(day, -3, max(order_date))."
    ],
    "blocks": [
     {
      "lang": "sql",
      "code": "{{ config(materialized='incremental', unique_key='order_id') }}\n\nselect order_id, order_date, qty * unit_price as revenue\nfrom {{ ref('stg_shop__orders') }}\n{% if is_incremental() %}\nwhere order_date >= (select max(order_date) - interval 3 day from {{ this }})\n{% endif %}",
      "status": "Run as part of the dbt project below (DuckDB)",
      "output": ""
     }
    ]
   },
   {
    "title": "Its tests",
    "text": [
     "Use: models/_shop.yml. Check the rows after each build."
    ],
    "blocks": [
     {
      "lang": "yaml",
      "code": "models:\n  - name: fct_orders\n    description: One row per order.\n    columns:\n      - name: order_id\n        data_tests: [unique, not_null]",
      "status": "Run as part of the dbt project below (DuckDB)",
      "output": ""
     }
    ]
   },
   {
    "title": "The staging model it reads",
    "text": [
     "Use: models/stg_shop__orders.sql."
    ],
    "blocks": [
     {
      "lang": "sql",
      "code": "select 1001 as order_id, date '2026-01-05' as order_date, 2 as qty, 800 as unit_price\nunion all\nselect 1002, date '2026-01-09', 10, 15",
      "status": "Run as part of the dbt project below (DuckDB)",
      "output": ""
     }
    ]
   },
   {
    "title": "Commands",
    "text": [
     "Use: build runs models, tests, seeds and snapshots in order. Run twice: the second run is incremental.",
     "Also: dbt seed loads small CSV files from Git. dbt snapshot keeps SCD type 2 history. source() reads raw tables. ref() reads another model."
    ],
    "blocks": [
     {
      "lang": "bash",
      "code": "dbt build\ndbt build --select stg_shop__orders+\ndbt compile --select fct_orders\ndbt docs generate",
      "status": "Run with dbt on DuckDB",
      "output": "dbt build: Done. PASS=4 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=4\ndbt build --select stg_shop__orders+: Done. PASS=4 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=4\ndbt compile --select fct_orders: ran\ndbt docs generate: Catalog written to target/catalog.json\nsecond build (incremental): Done. PASS=4 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=4"
     }
    ]
   }
  ]
 },
 {
  "id": "20-metrics-and-statistics",
  "title": "Metrics and statistics",
  "lessons": "none yet",
  "intro": [
   "A metric is a rule, not only a number. Write the rule one time, in one place."
  ],
  "setup": "import pandas as pd",
  "entries": [
   {
    "title": "Rate: do not average the rates",
    "text": [
     "Use: Divide the total by the total."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "sites = pd.DataFrame({\"site\": [\"A\", \"B\"], \"seen\": [1000, 100], \"on_time\": [600, 99]})\nrates = 100 * sites[\"on_time\"] / sites[\"seen\"]\nprint(\"wrong\", round(rates.mean(), 1))\nprint(\"right\", round(100 * sites[\"on_time\"].sum() / sites[\"seen\"].sum(), 1))",
      "status": "Run",
      "output": "wrong 79.5\nright 63.5"
     }
    ]
   },
   {
    "title": "Skewed values",
    "text": [
     "Use: For waits, show the median and the 90th percentile."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "waits = pd.Series([5, 6, 7, 8, 9, 10, 240])\nprint(round(waits.mean(), 1), waits.quantile([0.5, 0.9]).round(1).tolist())",
      "status": "Run",
      "output": "40.7 [8.0, 102.0]"
     }
    ]
   },
   {
    "title": "Fair comparison and small groups",
    "text": [
     "Use: Rules for reading a number."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Compare April with April: season and weekday change demand.\nShow the count next to the rate: 1 of 2 is 50%, and tells you very little.\nMost month-to-month moves are normal variation: use an SPC chart.",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Limits for an SPC chart (XmR)",
    "text": [
     "Use: A point outside the limits needs a reason."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def spc_limits(values: pd.Series) -> dict:\n    mean = values.mean()\n    moving_range = values.diff().abs().mean()\n    limits = {\"mean\": mean, \"lower\": mean - 2.66 * moving_range, \"upper\": mean + 2.66 * moving_range}\n    return {name: round(float(value), 1) for name, value in limits.items()}\n\nprint(spc_limits(pd.Series([52, 49, 51, 50, 53, 48, 70])))",
      "status": "Run",
      "output": "{'mean': 53.3, 'lower': 37.3, 'upper': 69.2}"
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "21-charts-and-answers",
  "title": "Charts and clear answers",
  "lessons": "none yet",
  "intro": [
   "Give the answer first, then the evidence."
  ],
  "setup": "import pandas as pd\nfrom pathlib import Path\n\nCSV = \"\"\"OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice\n1001,2026-01-05, acme ltd ,North,Laptop,2,800\n1002,2026-01-09,Birch Ltd,South,Mouse,10,15\n1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200\n1004,2026-02-20,Birch Ltd,East,Laptop,1,800\n1005,2026-03-02,Delta Ltd,South,Keyboard,5,40\n1006,2026-03-02,Delta Ltd,South,Keyboard,5,40\n\"\"\"\nPath(\"sales_practice.csv\").write_text(CSV, encoding=\"utf-8\")\ndf = pd.read_csv(\"sales_practice.csv\", parse_dates=[\"OrderDate\"])\n\n# clean = no stray spaces, no repeated order, with Revenue (5 rows)\nclean = df.assign(Customer=df[\"Customer\"].str.strip().str.title())\nclean = clean.drop_duplicates(subset=[\"OrderDate\", \"Customer\", \"Product\", \"Qty\"])\nclean = clean.assign(Revenue=clean[\"Qty\"] * clean[\"UnitPrice\"]).reset_index(drop=True)\n\ncustomers = pd.DataFrame({\n    \"Customer\": [\"Acme Ltd\", \"Birch Ltd\", \"Cobalt Ltd\", \"Delta Ltd\", \"Elm Ltd\"],\n    \"Segment\":  [\"SME\", \"Corporate\", \"SME\", \"Public\", \"SME\"],\n    \"Phone\":    [\"0113-496-0001\", \"0113-496-0002\", \"0113-496-0003\", \"0113-496-0004\", \"0113-496-0005\"],\n    \"Email\":    [\"buy@acme.example\", \"ap@birch.example\", \"po@cobalt.example\", \"it@delta.example\", \"hi@elm.example\"],\n})\nimport matplotlib\nmatplotlib.use(\"Agg\")\nimport matplotlib.pyplot as plt",
  "entries": [
   {
    "title": "Which chart",
    "text": [
     "Use: Start from the question."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "How did it change?            line; time on the x axis; add the target as a line\nWhich group is highest?       horizontal bar; sorted; axis starts at 0\nHow are values spread?        histogram\nDo two numbers move together? scatter; together does not mean cause",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Line chart with the message as the title",
    "text": [
     "Use: Save a PNG file."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "monthly = clean.groupby(clean[\"OrderDate\"].dt.strftime(\"%Y-%m\"))[\"Revenue\"].sum()\nfig, ax = plt.subplots(figsize=(7, 3.5))\nax.plot(monthly.index, monthly.values, marker=\"o\")\nax.set_title(\"Revenue fell each month from January\")\nax.set_ylabel(\"Revenue (GBP)\")\nax.set_ylim(bottom=0)\nax.spines[[\"top\", \"right\"]].set_visible(False)\nfig.savefig(\"revenue.png\", dpi=150, bbox_inches=\"tight\")\nprint(monthly.tolist())",
      "status": "Run",
      "output": "[1750, 1400, 200]"
     }
    ]
   },
   {
    "title": "Three sentences",
    "text": [
     "Use: Write the answer."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Say what happened. Say how sure you are. Say what the reader can do next.",
      "status": "",
      "output": ""
     }
    ]
   }
  ],
  "setup_lang": "python"
 },
 {
  "id": "22-team-and-ci",
  "title": "Work in a team",
  "lessons": "065, 066",
  "intro": [
   "Another person reads the logic before it is live."
  ],
  "setup": "",
  "entries": [
   {
    "title": "Habits",
    "text": [
     "Use: Small, safe changes."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Pull request     push a branch, open a PR, another person reads it\nSmall commits    one change each, so you can find and undo a mistake\nCI               run the tests on each PR\nData contract    column names, types, grain and owner, written down\nFreshness check  compare max(load_time) with now; find a stopped feed early\nSafe to rerun    delete and insert one period in one transaction\nSQL style        sqlfluff lint models",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "CI file",
    "text": [
     "Use: Save as .github/workflows/ci.yml."
    ],
    "blocks": [
     {
      "lang": "yaml",
      "code": "name: ci\non: pull_request\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v6\n      - uses: actions/setup-python@v6\n        with: {python-version: \"3.13\"}\n      - run: pip install -r requirements.txt\n      - run: pytest",
      "status": "YAML parsed. Not run on GitHub",
      "output": ""
     }
    ]
   }
  ]
 },
 {
  "id": "23-nhs-data-rules",
  "title": "NHS data rules",
  "lessons": "068",
  "intro": [
   "These rules are for made-up practice data. At work, follow the NHS Data Dictionary and local policy."
  ],
  "setup": "",
  "entries": [
   {
    "title": "NHS number check digit",
    "text": [
     "Use: 10 digits. The last digit is a Modulus 11 check. Store it as text. A valid number can still be the wrong person.",
     "Checked 1 January 2027: https://en.wikipedia.org/wiki/NHS_number",
     "Numbers that start with 999 are kept for tests. Never put a real number in a practice file."
    ],
    "blocks": [
     {
      "lang": "python",
      "code": "def nhs_number_ok(number: str) -> bool:\n    if len(number) != 10 or not number.isdigit():\n        return False\n    total = sum(int(d) * w for d, w in zip(number[:9], range(10, 1, -1)))\n    check = 11 - total % 11\n    check = 0 if check == 11 else check\n    return check != 10 and check == int(number[9])\n\nfor number in [\"9434765919\", \"9434765918\", \"9990000000\"]:\n    print(number, nhs_number_ok(number))",
      "status": "Run",
      "output": "9434765919 True\n9434765918 False\n9990000000 False"
     }
    ]
   },
   {
    "title": "Measures and traps",
    "text": [
     "Use: Common definitions. Check them against the Data Dictionary before you use them."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Episode and spell   an episode is one consultant's care; a spell is the whole stay\nFour-hour standard  arrival to departure within 4 hours; show department types separately\nRTT                 under 18 weeks from clock start; open and completed pathways differ\nDNA rate            DNA / (attended + DNA); cancellations are not in the bottom number\nLength of stay      count midnights; a same-day stay is 0\nBed occupancy       occupied / available beds at midnight; it misses day cases\nReadmission         emergency return within 30 days; published measures exclude more\nIMD decile          1 most deprived, 10 least; describes an area, not a person",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Current targets (England)",
    "text": [
     "Use: These change. Checked 1 January 2027."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "A&E four-hour:   82% by March 2027\nRTT 18 weeks:    national 70% for 2026/27; 92% by the end of 2028/29\nSource: https://www.england.nhs.uk/long-read/medium-term-planning-framework-delivering-change-together-2026-27-to-2028-29/",
      "status": "",
      "output": ""
     }
    ]
   },
   {
    "title": "Protect patients",
    "text": [
     "Use: Every time."
    ],
    "blocks": [
     {
      "lang": "text",
      "code": "Use the fewest columns that answer the question.\nRemove or replace identifiers before you share.\nHide small counts; use the limit in local policy.\nCheck that totals do not reveal a hidden count.\nNever put patient data in Git, email or an AI tool that is not approved.",
      "status": "",
      "output": ""
     }
    ]
   }
  ]
 },
 {
  "id": "24-tsql-traps",
  "title": "MSSQL: traps to check",
  "lessons": "001, 003, 004, 019, 026",
  "intro": [
   "[WORK] SQL Server 2017, temporary tables only. Run the setup block in SSMS first.",
   "The build checks these results on DuckDB through a translation. That is practice only. To prove them on SQL Server, run reference_tsql_selftest.sql in SSMS."
  ],
  "setup": "DROP TABLE IF EXISTS #Visits;\nCREATE TABLE #Visits (VisitID int, Site varchar(10), ArrivedAt datetime2, Minutes int);\nINSERT INTO #Visits VALUES\n (1,'North','2026-01-01 09:00',30), (2,'North','2026-01-01 10:00',90),\n (3,'North','2026-01-02 11:00',90), (4,'South','2026-01-02 12:00',NULL),\n (5,'South','2026-01-03 13:00',200);",
  "entries": [
   {
    "title": "Order of work: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY",
    "text": [
     "Use: WHERE filters rows. HAVING filters groups. Only ORDER BY can use a SELECT alias.",
     "SQL Server gives whole numbers here, 200 and 70, because Minutes is int. Use AVG(Minutes * 1.0) for decimals."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SELECT Site, AVG(Minutes) AS AvgMinutes\nFROM #Visits\nWHERE Minutes > 0\nGROUP BY Site\nHAVING AVG(Minutes) > 60\nORDER BY AvgMinutes DESC;",
      "status": "Checked on DuckDB only, not on SQL Server",
      "output": " Site  AvgMinutes\nSouth       200.0\nNorth        70.0"
     }
    ]
   },
   {
    "title": "NULL",
    "text": [
     "Use: Nothing equals NULL, not even NULL. Use IS NULL."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SELECT COUNT(*) AS AllRows, COUNT(Minutes) AS WithValue,\n       SUM(CASE WHEN Minutes = NULL THEN 1 ELSE 0 END) AS EqualsNull,\n       SUM(CASE WHEN Minutes IS NULL THEN 1 ELSE 0 END) AS IsNull\nFROM #Visits;",
      "status": "Checked on DuckDB only, not on SQL Server",
      "output": " AllRows  WithValue  EqualsNull  IsNull\n       5          4         0.0     1.0"
     }
    ]
   },
   {
    "title": "RANK, DENSE_RANK, ROW_NUMBER",
    "text": [
     "Use: RANK leaves a gap after a tie. DENSE_RANK does not. ROW_NUMBER has no ties."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SELECT VisitID, Minutes,\n       RANK()       OVER (ORDER BY Minutes DESC) AS Rnk,\n       DENSE_RANK() OVER (ORDER BY Minutes DESC) AS DenseRnk,\n       ROW_NUMBER() OVER (ORDER BY Minutes DESC, VisitID) AS RowNum\nFROM #Visits\nWHERE Minutes IS NOT NULL\nORDER BY RowNum;",
      "status": "Checked on DuckDB only, not on SQL Server",
      "output": " VisitID  Minutes  Rnk  DenseRnk  RowNum\n       5      200    1         1       1\n       2       90    2         2       2\n       3       90    2         2       3\n       1       30    4         3       4"
     }
    ]
   },
   {
    "title": "Filter a window result",
    "text": [
     "Use: WHERE cannot see a window column. Wrap it in a CTE."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "WITH Numbered AS (\n    SELECT Site, VisitID,\n           ROW_NUMBER() OVER (PARTITION BY Site ORDER BY ArrivedAt DESC, VisitID DESC) AS n\n    FROM #Visits\n)\nSELECT Site, VisitID FROM Numbered WHERE n = 1 ORDER BY Site;",
      "status": "Checked on DuckDB only, not on SQL Server",
      "output": " Site  VisitID\nNorth        3\nSouth        5"
     }
    ]
   },
   {
    "title": "LAST_VALUE needs a full frame",
    "text": [
     "Use: The default frame ends at the current row."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SELECT VisitID,\n       LAST_VALUE(VisitID) OVER (PARTITION BY Site ORDER BY ArrivedAt) AS DefaultFrame,\n       LAST_VALUE(VisitID) OVER (PARTITION BY Site ORDER BY ArrivedAt\n           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS FullFrame\nFROM #Visits\nORDER BY VisitID;",
      "status": "Checked on DuckDB only, not on SQL Server",
      "output": " VisitID  DefaultFrame  FullFrame\n       1             1          3\n       2             2          3\n       3             3          3\n       4             4          5\n       5             5          5"
     }
    ]
   },
   {
    "title": "Percentile",
    "text": [
     "Use: PERCENTILE_DISC returns a value that exists. SQL Server needs OVER and DISTINCT."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SELECT DISTINCT Site,\n       PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY Minutes) OVER (PARTITION BY Site) AS Median\nFROM #Visits;",
      "status": "Not run: DuckDB cannot check this T-SQL form; use the selftest",
      "output": ""
     }
    ]
   },
   {
    "title": "Dates with times",
    "text": [
     "Use: Take a whole day with >= and <."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SELECT COUNT(*) AS OnSecondJan\nFROM #Visits\nWHERE ArrivedAt >= '2026-01-02' AND ArrivedAt < '2026-01-03';",
      "status": "Checked on DuckDB only, not on SQL Server",
      "output": " OnSecondJan\n           2"
     }
    ]
   },
   {
    "title": "UK date settings can misread datetime",
    "text": [
     "Use: Use date or datetime2 for new columns. With British language settings, the old datetime type reads '2026-01-02' as 1 February."
    ],
    "blocks": [
     {
      "lang": "tsql",
      "code": "SET LANGUAGE British;\nSELECT MONTH(CAST('2026-01-02' AS datetime))  AS OldType,   -- 2\n       MONTH(CAST('2026-01-02' AS datetime2)) AS NewType;   -- 1",
      "status": "Not run: depends on the SQL Server language setting; see the selftest",
      "output": ""
     }
    ]
   }
  ],
  "setup_lang": "tsql"
 }
];
