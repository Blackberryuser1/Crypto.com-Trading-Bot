import os
import ccxt
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("CRYPTOCOM_API_KEY")
API_SECRET = os.getenv("CRYPTOCOM_API_SECRET")
TESTNET = os.getenv("CRYPTOCOM_SANDBOX", "true").lower() in ("1", "true", "yes")

exchange = ccxt.cryptocom({
    "apiKey": API_KEY,
    "secret": API_SECRET,
    "enableRateLimit": True,
})

try:
    if TESTNET:
        exchange.set_sandbox_mode(True)
except Exception:
    pass  # Sandbox may not be supported

exchange.load_markets()

def place_cryptocom_order(side: str, symbol: str, amount: float):
    """
    Place a crypto market order on Crypto.com.
    symbol: e.g. "BTC/USDT"
    amount: base asset units
    """
    if side not in ["buy", "sell"]:
        raise ValueError("Invalid side for Crypto.com order")

    if symbol not in exchange.markets:
        raise ValueError(f"Symbol not supported on Crypto.com: {symbol}")

    order = exchange.create_order(
        symbol=symbol,
        type="market",
        side=side,
        amount=amount
    )
    return order