from loader import load_data
import pandas as pd

clients_df = load_data()[0]
invoices_df = load_data()[1]
line_items_df = load_data()[2]

merged_df = pd.merge(
    invoices_df,
    clients_df[["client_id", "client_name"]],
    how="left",
    on="client_id"
)

def get_clients_by_country(clients_df, country):
    result = clients_df[clients_df['country'] == country]
    return result[["client_id", "client_name", "industry"]]

def get_all_clients_with_industry(clients_df):
    return clients_df[["client_id", "client_name", "industry", "country"]]

def get_invoices_of_month(invoices_df, month: int):
    assert 1 <= month <= 12, "Month must be between 1 and 12"

    result = invoices_df[invoices_df["invoice_date"].dt.month == month]
    return result[["invoice_id", "client_id", "invoice_date", "status"]]

def get_invoices_by_status(invoices_df, status):
    status = status.lower()
    result = invoices_df[invoices_df["status"].str.lower() == status]
    return result

def get_number_line_items(line_items_df):
    result = (
        line_items_df
        .groupby("service_name")
        .size()
        .reset_index(name = "count")
    )
    return result 

def get_invoices_of_client(merged_df, client_name):
    result = merged_df[merged_df["client_name"] == client_name] 
    return result[["invoice_id", "invoice_date", "due_date", "status"]]

def get_invoices_of_client_in_month(merged_df, client_name, month):
    result = merged_df[(merged_df["client_name"] == client_name) & (merged_df["invoice_date"].dt.month == month)]
    return result[["invoice_id", "invoice_date", "currency", "status"]]

def get_line_items_invoice_id(line_items_df, invoice_id):

    result = line_items_df[line_items_df["invoice_id"] == invoice_id].copy()

    result["line_total"] = ( 
                            result["quantity"] 
                            * result["unit_price"] 
                            * (1 + result["tax_rate"])
                            )   

    return result[["service_name", "quantity", "unit_price", "tax_rate", "line_total"]]

def total_billed_amount_for_year(line_items_df, invoices_df, year):

    line_items_df["line_total"] = (
    line_items_df["quantity"]
    * line_items_df["unit_price"]
    * (1 + line_items_df["tax_rate"])
    )

    merged_df = pd.merge(
        line_items_df,
        invoices_df[["invoice_id", "invoice_date", "client_id"]],
        how="left",
        on="invoice_id"
        )

    result = merged_df[merged_df["invoice_date"].dt.year == year]

    result = (
        result
        .groupby("client_id")["line_total"]
        .sum()
        .reset_index(name="total_billed")
        )

    return result

def highest_billed_client_of_the_year(line_items_df, invoices_df, clients_df, year):

    df = line_items_df.copy()


    df["line_total"] = (
        df["quantity"] 
        * df["unit_price"] 
        * (1 + df["tax_rate"])
        )

    merged_df = pd.merge(
        df, 
        invoices_df[["invoice_id", "invoice_date", "client_id"]], 
        how="left", 
        on="invoice_id"
        )

    merged_df = pd.merge(
        merged_df,
        clients_df[["client_id", "client_name"]], 
        how="left", 
        on="client_id"
        )

    result = merged_df[merged_df["invoice_date"].dt.year == year]
    result = ( 
            result
            .groupby("client_name")["line_total"]
            .sum()
            .reset_index(name="total_billed")
            )

    highest_billed_client = result.sort_values(by="total_billed", ascending=False).head(1)
    return highest_billed_client


