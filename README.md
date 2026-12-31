# Retail Performance Dashboard

**A Power BI report that turns one million rows of sales into three pages a manager can use.**

## What it is

It answers three questions about an online gift store: how are we doing, what sells and what comes back, and which
customers are we losing?

![Overview page](docs/media/overview.png)

▶ **[Watch the video overview](docs/media/overview-video.mp4)** (1 min 13 s, narrated)

🧪 **[How to test it, in one image](docs/media/how-to-test.png)**

> Personal portfolio project with real, public data:
> [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), by Daqing Chen, UCI Machine Learning
> Repository, licensed under CC BY 4.0. Product names were tidied and invalid rows were removed.

## What it has today

### What the data shows

Results of 2011, up to 9 December, compared with the same days of 2010:

| Finding | Numbers |
|---|---|
| **Growth came from larger orders, not from more orders** | Net revenue +2.7%, orders −3.6%, average order value +9.1% |
| **Two cancelled orders distort the returns** | The return rate rose to 4.8%, but two products account for 54% of the returned value |
| **The business depends on loyal customers** | Loyal customers bring 68% of the net revenue |
| **There is a list of customers to win back** | 302 customers with five or more orders have not bought for over 180 days |

### The pages

**Products and returns:** the best sellers, the most returned products and what returns cost.

![Products and returns page](docs/media/products.png)

**Customers:** new and returning customers by month, and five segments based on the last purchase and the number of orders.

![Customers page](docs/media/customers.png)

| Segment | Last purchase | Orders |
|---|---|---|
| Loyal | up to 90 days ago | 5 or more |
| Active | up to 90 days ago | up to 4 |
| Cooling down | 91 to 180 days ago | any |
| At risk, was loyal | more than 180 days ago | 5 or more |
| Lost | more than 180 days ago | up to 4 |

## How it works

### Why the numbers can be trusted

- **Fair comparison.** The data ends on 9 December 2011. The report compares it with 2010 up to the same day; a plain
  year-over-year formula would show a drop of 1.3% instead of a growth of 2.7%.
- **Nothing disappears silently.** [data-quality.csv](output_data/data-quality.csv) shows how many rows were removed and why:

| Step | Rows |
|---|---:|
| Rows in the original file | 1,067,371 |
| Same period present in both sheets | −22,523 |
| Repeated rows | −11,812 |
| Not a product (postage, fees, tests, adjustments) | −5,980 |
| No price (stock corrections) | −5,928 |
| **Rows in the dashboard** | **1,021,128** |

- **One definition per number.** Every measure is written once, in the `Key measures` table, with a description.
- **Checked twice.** The main totals of the report were compared with a separate calculation in Python.
- **Known limit.** 22% of the rows have no customer number. They count as revenue, but not in the customer pages.

### How it is built

```
app/prepare_data.py                     downloads, cleans and checks the data
app/Retail Performance.pbip             open this file in Power BI Desktop
app/Retail Performance.SemanticModel/   tables, relationships and DAX measures, as text
app/Retail Performance.Report/          pages and visuals, as text
output_data/                            the finished report, its tables, and what was removed and why
tests/                                  15 tests of the cleaning rules and segments
```

The model is a star: one `Sales` table connected to `Calendar`, `Products` and `Customers`. The report is saved as a
Power BI project, so every change to a measure or to a page can be reviewed in Git.

## How to use it

**The quick way:** open [output_data/Retail Performance.pbix](output_data/) in
[Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (free, Windows). The data is
already inside. Without Power BI, see the PDF in the same folder.

**To build everything again,** you need Python 3.11 or newer and Power BI Desktop.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r app/requirements.txt
python app/prepare_data.py          # downloads 45 MB on the first run, writes output_data
```

1. Open `app/Retail Performance.pbip`.
2. In **Transform data → Edit parameters**, set `DataFolder` to the full path of your `output_data\model` folder.
3. Select **Refresh**.

**Built with** Power BI, DAX, Power Query, Python, pandas and pytest.

## Status

Finished. Published as a portfolio project.

### How this project was built

Scope and review by João Mhurilo; implementation pair-programmed with an AI assistant (Claude) under that direction.
