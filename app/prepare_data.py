"""Prepares the retail transactions for the Power BI model.

    python app/prepare_data.py        downloads the data on the first run

Reads the original spreadsheet, removes what is not a real sale or return, and writes one fact table
(sales) and two dimensions (products, customers) to output_data/model. Copies that open in Excel go to output_data/,
with a quality report that lists every group of removed rows.
"""
import string
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

PROJECT_FOLDER = Path(__file__).resolve().parents[1]
RAW_FOLDER, MODEL_FOLDER = PROJECT_FOLDER / "input_data" / "raw", PROJECT_FOLDER / "output_data" / "model"
RESULTS_FOLDER = PROJECT_FOLDER / "output_data"
DATASET_ADDRESS = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
SPREADSHEET = RAW_FOLDER / "online_retail_II.xlsx"
COLUMN_NAMES = {
    "Invoice": "invoice", "StockCode": "product_code", "Description": "description", "Quantity": "quantity",
    "InvoiceDate": "invoice_time", "Price": "unit_price", "Customer ID": "customer_id", "Country": "country",
}


def download_spreadsheet() -> None:
    if SPREADSHEET.exists():
        return
    RAW_FOLDER.mkdir(parents=True, exist_ok=True)
    zip_file = RAW_FOLDER / "online_retail_ii.zip"
    if not zip_file.exists():
        urllib.request.urlretrieve(DATASET_ADDRESS, zip_file)
    with zipfile.ZipFile(zip_file) as archive:
        archive.extractall(RAW_FOLDER)


def read_transactions() -> pd.DataFrame:
    """Both sheets of the spreadsheet. A copy is kept in Parquet, because reading Excel takes minutes."""
    fast_copy = RAW_FOLDER / "transactions.parquet"
    if not fast_copy.exists():
        download_spreadsheet()
        text_columns = {"Invoice": str, "StockCode": str, "Description": str, "Country": str}
        sheets = pd.read_excel(SPREADSHEET, sheet_name=None, engine="calamine", dtype=text_columns)
        pd.concat(sheets, names=["sheet"]).reset_index(level="sheet").to_parquet(fast_copy, index=False)
    return pd.read_parquet(fast_copy).rename(columns=COLUMN_NAMES)


def clean_transactions(transactions: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns the valid sales and returns, and a report of what was removed and why."""
    report = [("Rows in the original file", len(transactions), None)]

    def remove(rows_to_remove: pd.Series, reason: str) -> None:
        nonlocal transactions
        removed = transactions[rows_to_remove]
        report.append((reason, -len(removed), round((removed["quantity"] * removed["unit_price"]).sum(), 2)))
        transactions = transactions[~rows_to_remove]

    transactions = transactions.assign(product_code=transactions["product_code"].str.strip().str.upper())
    # The two sheets overlap: the first days of December 2010 are in both.
    in_last_sheet = transactions["sheet"] == transactions["sheet"].max()
    last_sheet_start = transactions.loc[in_last_sheet, "invoice_time"].min()
    remove(~in_last_sheet & (transactions["invoice_time"] >= last_sheet_start), "Same period present in both sheets")
    remove(transactions.drop(columns="sheet").duplicated(), "Repeated rows")
    # Products have five digits, sometimes with letters. Postage, fees, tests and adjustments do not.
    remove(~transactions["product_code"].str.match(r"^\d{5}[A-Z]*$"), "Not a product (postage, fees, tests, adjustments)")
    remove(transactions["unit_price"] <= 0, "No price (stock corrections)")

    is_return = transactions["invoice"].str.startswith("C")
    remove(~is_return & (transactions["quantity"] <= 0), "Negative quantity without a credit note")
    transactions = transactions.assign(
        kind=transactions["invoice"].str.startswith("C").map({True: "Return", False: "Sale"}),
        amount=(transactions["quantity"] * transactions["unit_price"]).round(2),
        customer_id=transactions["customer_id"].astype("Int64"),
        invoice_date=transactions["invoice_time"].dt.normalize(),
    ).drop(columns="sheet")
    report.append(("Rows in the dashboard", len(transactions), round(transactions["amount"].sum(), 2)))
    return transactions, pd.DataFrame(report, columns=["step", "rows", "amount"])


def build_products(transactions: pd.DataFrame) -> pd.DataFrame:
    """One name per product: the most frequent description of its sales."""
    named_sales = transactions[(transactions["kind"] == "Sale") & transactions["description"].notna()]
    names = named_sales.assign(description=named_sales["description"].str.replace(" ,", ",").map(string.capwords))
    names = names.groupby(["product_code", "description"]).size().reset_index(name="times")
    names = names.sort_values(["times", "description"], ascending=[False, True]).drop_duplicates("product_code")
    products = transactions[["product_code"]].drop_duplicates().merge(names, how="left", on="product_code")
    products["product_name"] = products["description"].fillna("Product " + products["product_code"])
    return products[["product_code", "product_name"]].sort_values("product_code")


def classify_customer(days_since_purchase: int, orders: int) -> str:
    """Segments that a sales team can act on. Limits: 90 and 180 days without buying, 5 orders."""
    if days_since_purchase <= 90:
        return "Loyal" if orders >= 5 else "Active"
    if days_since_purchase <= 180:
        return "Cooling down"
    return "At risk, was loyal" if orders >= 5 else "Lost"


def build_customers(transactions: pd.DataFrame) -> pd.DataFrame:
    last_day = transactions["invoice_date"].max()
    sales = transactions[(transactions["kind"] == "Sale") & transactions["customer_id"].notna()]
    customers = sales.groupby("customer_id").agg(
        first_purchase=("invoice_date", "min"), last_purchase=("invoice_date", "max"), orders=("invoice", "nunique"),
    ).reset_index()
    days_since_purchase = (last_day - customers["last_purchase"]).dt.days
    customers["segment"] = [classify_customer(days, orders) for days, orders in zip(days_since_purchase, customers["orders"])]
    return customers


def summarize_months(transactions: pd.DataFrame) -> pd.DataFrame:
    """The numbers behind the charts, by month."""
    is_sale = transactions["kind"] == "Sale"
    sales = transactions[is_sale]
    months = pd.DataFrame({
        "gross_sales": sales.groupby(sales["invoice_date"].dt.strftime("%Y-%m"))["amount"].sum(),
        "returned_value": -transactions[~is_sale].groupby(transactions["invoice_date"].dt.strftime("%Y-%m"))["amount"].sum(),
        "orders": sales.groupby(sales["invoice_date"].dt.strftime("%Y-%m"))["invoice"].nunique(),
        "active_customers": sales.groupby(sales["invoice_date"].dt.strftime("%Y-%m"))["customer_id"].nunique(),
    }).fillna({"returned_value": 0})
    months.insert(2, "net_revenue", months["gross_sales"] - months["returned_value"])
    return months.round(2).rename_axis("month").reset_index()


def main() -> None:
    transactions, quality_report = clean_transactions(read_transactions())
    MODEL_FOLDER.mkdir(parents=True, exist_ok=True)
    fact_columns = ["invoice", "invoice_date", "customer_id", "product_code", "country", "kind", "quantity", "amount"]
    transactions[fact_columns].to_parquet(MODEL_FOLDER / "sales.parquet", index=False)
    products, customers = build_products(transactions), build_customers(transactions)
    products.to_parquet(MODEL_FOLDER / "products.parquet", index=False)
    customers.to_parquet(MODEL_FOLDER / "customers.parquet", index=False)
    # Copies that open in Excel. The one million rows of sales stay only in output_data/model.
    RESULTS_FOLDER.mkdir(exist_ok=True)
    for name, table in {"products": products, "customers": customers, "monthly_sales": summarize_months(transactions), "data-quality": quality_report}.items():
        table.to_csv(RESULTS_FOLDER / f"{name}.csv", index=False, lineterminator="\n")
    print(quality_report.to_string(index=False))


if __name__ == "__main__":
    main()
