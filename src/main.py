from loader import load_data
from agent import create_agent

clients_df, invoices_df, line_items_df = load_data()

agent = create_agent(clients_df, invoices_df, line_items_df)

question = input("Ask a question: ")
response = agent.invoke({"input": question})

print(response)