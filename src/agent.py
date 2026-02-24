"""
Agent for Q&A over tabular data: tool-calling loop using Groq API.
No LangChain: uses llm.chat() and a custom tool decorator so new tools can be added without changing the LLM setup.
"""
import json
import inspect
from typing import Any, Callable, Optional

import pandas as pd

from retrieval import *
from llm import chat as llm_chat


# --- Tool decorator: keeps @tool style, produces Groq-compatible schema ---
def tool(func: Callable[..., str]) -> Callable[..., str]:
    """Decorate a function as a tool; name and schema are derived for the Groq API."""
    sig = inspect.signature(func)
    params = {}
    required = []
    for name, param in sig.parameters.items():
        if name in ("clients_df", "invoices_df", "line_items_df", "merged_df"):
            continue  # injected, not part of tool schema
        ann = param.annotation
        if ann is inspect.Parameter.empty:
            ptype = "string"
        elif ann is int:
            ptype = "integer"
        elif ann is float:
            ptype = "number"
        elif ann is bool:
            ptype = "boolean"
        else:
            ptype = "string"
        params[name] = {"type": ptype, "description": name.replace("_", " ")}
        if param.default is inspect.Parameter.empty:
            required.append(name)
    schema = {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": (func.__doc__ or func.__name__).strip().split("\n")[0],
            "parameters": {
                "type": "object",
                "properties": params,
                "required": required,
            },
        },
    }
    func._tool_schema = schema  # type: ignore[attr-defined]
    return func


def create_agent(clients_df: pd.DataFrame, invoices_df: pd.DataFrame, line_items_df: pd.DataFrame):
    """Build the agent with tools bound to the given dataframes. Returns an executor with .invoke({"input": question})."""
    merged_df = pd.merge(
        invoices_df,
        clients_df[["client_id", "client_name"]],
        how="left",
        on="client_id",
    )

    @tool
    def clients_by_country(country: str) -> str:
        """Get clients filtered by country."""
        result = get_clients_by_country(clients_df, country)
        return result.to_string()

    @tool
    def all_clients_with_industry() -> str:
        """Get all clients with their industry and country."""
        result = get_all_clients_with_industry(clients_df)
        return result.to_string()

    @tool
    def invoives_of_month(month: int) -> str:
        """Get invoices for a given month (1-12)."""
        result = get_invoices_of_month(invoices_df, month)
        return result.to_string()

    @tool
    def invoices_by_status(status: str) -> str:
        """Get invoices by status (e.g. paid, pending)."""
        result = get_invoices_by_status(invoices_df, status)
        return result.to_string()

    @tool
    def number_line_items() -> str:
        """Get count of line items per service name."""
        result = get_number_line_items(line_items_df)
        return result.to_string()

    @tool
    def invoices_of_client(client_name: str) -> str:
        """Get invoices for a client by name."""
        result = get_invoices_of_client(merged_df, client_name)
        return result.to_string()

    @tool
    def invoices_of_client_in_month(client_name: str, month: str) -> str:
        """Get invoices for a client in a given month (1-12)."""
        result = get_invoices_of_client_in_month(merged_df, client_name, int(month))
        return result.to_string()

    @tool
    def line_items_invoice_id(invoice_id: str) -> str:
        """Get line items for an invoice by ID."""
        result = get_line_items_invoice_id(line_items_df, invoice_id)
        return result.to_string()

    @tool
    def total_billed(year: int) -> str:
        """Get total billed per client for a given year."""
        result = total_billed_amount_for_year(line_items_df, invoices_df, year)
        return result.to_string()

    @tool
    def highest_billed_client(year: int) -> str:
        """Get the highest billed client for a given year."""
        result = highest_billed_client_of_the_year(line_items_df, invoices_df, clients_df, year)
        return result.to_string()

    tools_list = [
        clients_by_country,
        all_clients_with_industry,
        invoives_of_month,
        invoices_by_status,
        number_line_items,
        invoices_of_client,
        invoices_of_client_in_month,
        line_items_invoice_id,
        total_billed,
        highest_billed_client,
    ]
    tool_schemas = [f._tool_schema for f in tools_list]
    name_to_fn = {f.__name__: f for f in tools_list}

    system_message = (
        "You are a financial data assistant. "
        "Use tools to answer questions. "
        "Do not hallucinate numbers. "
        "If data is not available, say so."
    )

    def execute_tool(name: str, arguments: str) -> str:
        fn = name_to_fn.get(name)
        if not fn:
            return f"Unknown tool: {name}"
        try:
            args = json.loads(arguments) if arguments else {}
            return fn(**args)
        except Exception as e:
            return f"Error: {e}"

    def run_agent(user_input: str, *, model: Optional[str] = None, verbose: bool = True) -> str:
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_input},
        ]
        while True:
            reply = llm_chat(
                messages,
                model=model,
                temperature=0,
                tools=tool_schemas,
                tool_choice="auto",
            )
            print("Reply:", reply)
            # break
            messages.append(reply)

            if not reply.get("tool_calls"):
                return (reply.get("content") or "").strip()

            for tc in reply["tool_calls"]:
                name = tc["function"]["name"]
                args = tc["function"].get("arguments") or "{}"
                if verbose:
                    print(f"Tool: {name}({args})")
                result = execute_tool(name, args)
                if verbose:
                    print(f"Result: {result[:200]}...")
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": result,
                })

    class Executor:
        def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
            question = inputs.get("input", "")
            output = run_agent(question, verbose=True)
            return {"output": output}

    return Executor()
