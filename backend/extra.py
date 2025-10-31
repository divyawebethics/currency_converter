from langchain.tools import tool
import requests

@tool("convert_currency", return_direct=True)
def convert_currency(amount: float, from_currency: str, to_currency: str):
    """Convert an amount from one currency to another."""
    try:
        url = f"https://api.exchangerate.host/convert?from={from_currency}&to={to_currency}&amount={amount}"
        response = requests.get(url).json()
        if "result" in response:
            return f"{amount} {from_currency} = {response['result']:.2f} {to_currency}"
        return "Unable to fetch conversion data."
    except Exception as e:
        return str(e)


@tool("get_exchange_rate", return_direct=True)
def get_exchange_rate(from_currency: str, to_currency: str):
    """Get current exchange rate between two currencies."""
    try:
        url = f"https://api.exchangerate.host/latest?base={from_currency}&symbols={to_currency}"
        response = requests.get(url).json()
        rate = response["rates"].get(to_currency)
        if rate:
            return f"1 {from_currency} = {rate:.3f} {to_currency}"
        return "Unable to fetch exchange rate."
    except Exception as e:
        return str(e)


@tool("get_currency_news", return_direct=True)
def get_currency_news(currency: str):
    """Explain why the currency value is rising or dropping."""
    # (Here we simulate a reasoning-based answer)
    # In production, you could integrate SERPAPI or a finance API.
    return (f"The recent movement in {currency} could be due to changes in interest rates, "
            "economic performance, or global market sentiment. For example, if the country's "
            "inflation rises, the currency tends to weaken as investor confidence drops.")
