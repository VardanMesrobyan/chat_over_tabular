import pandas as pd 


def load_data():
    clients = pd.read_excel('data/Clients.xlsx')
    invoices = pd.read_excel('data/Invoices.xlsx')
    line_items = pd.read_excel('data/InvoiceLineItems.xlsx')
    

    invoices["invoice_date"] = pd.to_datetime(invoices["invoice_date"])
    invoices["due_date"] = pd.to_datetime(invoices["due_date"])


    return clients, invoices, line_items
