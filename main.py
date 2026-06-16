from src.order import Order
from src.exchange import Exchange
from src.trader import Trader

t1 = Trader("T1", "Random", 1000, 5)
t2 = Trader("T2", "Random", 1000, 5)
t3 = Trader("T3", "Random", 1000, 5)

traders = {
    "T1": t1,
    "T2": t2,
    "T3": t3
}

orders = [
    Order(1, "T1", "SELL", 98, 1),
    Order(2, "T2", "SELL", 99, 1),
    Order(3, "T3", "BUY", 102, 1)
]

exchange = Exchange()

leftovers = exchange.settle_day(orders, traders)

print("Trades:")
for trade in exchange.trade_history:
    print(trade)

print("\nLeftovers:")
for order in leftovers:
    print(order)


print("\nTraders:")
print(t1)
print(t2)
print(t3)