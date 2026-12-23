import pandas as pd
import pytest

from prepare_data import build_customers, build_products, classify_customer, clean_transactions, summarize_months


def row(sheet="Year 2010-2011", invoice="1", code="10001", quantity=2, price=5.0, time="2011-01-10 10:00", customer=1.0, description="50'S RED  MUG , SMALL"):
    return {"sheet": sheet, "invoice": invoice, "product_code": code, "description": description, "quantity": quantity,
            "invoice_time": pd.Timestamp(time), "unit_price": price, "customer_id": customer, "country": "France"}


def clean(*rows):
    return clean_transactions(pd.DataFrame(rows))


def test_period_in_both_sheets_is_counted_once():
    sales, _ = clean(row("Year 2009-2010", time="2010-11-30 09:00"), row("Year 2009-2010", time="2010-12-01 09:00"), row(time="2010-12-01 09:00"))
    assert sales["amount"].sum() == 20


@pytest.mark.parametrize("bad_row", [
    row(), row(invoice="2", code="POST"), row(invoice="2", code="TEST001"), row(invoice="2", price=0), row(invoice="2", quantity=-3)])
def test_invalid_rows_are_removed_and_reported(bad_row):
    sales, report = clean(row(), bad_row)
    assert len(sales) == 1
    assert report["rows"].iloc[:-1].sum() == report["rows"].iloc[-1]


def test_credit_notes_become_returns():
    sales, _ = clean(row(), row(invoice="C2", quantity=-1))
    assert sales.set_index("kind")["amount"].to_dict() == {"Sale": 10, "Return": -5}


def test_product_gets_its_most_frequent_name():
    sales, _ = clean(row(), row(invoice="2"), row(invoice="3", description="damaged?"))
    assert build_products(sales)["product_name"].tolist() == ["50's Red Mug, Small"]


@pytest.mark.parametrize("days, orders, segment", [
    (90, 5, "Loyal"), (90, 4, "Active"), (91, 9, "Cooling down"), (181, 5, "At risk, was loyal"), (181, 1, "Lost")])
def test_customer_segments(days, orders, segment):
    assert classify_customer(days, orders) == segment


def test_sales_without_customer_do_not_create_a_customer():
    sales, _ = clean(row(), row(invoice="2", customer=None))
    assert build_customers(sales)["customer_id"].tolist() == [1]


def test_monthly_summary():
    sales, _ = clean(row(), row(invoice="2", customer=2.0, time="2011-02-03 10:00"), row(invoice="C3", quantity=-1, time="2011-02-04 10:00"))
    months = summarize_months(sales).set_index("month")
    assert months.loc["2011-01", ["gross_sales", "returned_value", "net_revenue", "orders", "active_customers"]].tolist() == [10, 0, 10, 1, 1]
    assert months.loc["2011-02", ["gross_sales", "returned_value", "net_revenue", "orders", "active_customers"]].tolist() == [10, 5, 5, 1, 1]
