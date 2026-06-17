from src.order import Order
from src.exchange import Exchange
from src.trader import Trader, RandomTrader



traders = {
    trader.trader_id: trader
    for trader in [
        RandomTrader("T1", 1000, 5),
        RandomTrader("T2", 1000, 5),
        RandomTrader("T3", 1000, 5),
        RandomTrader("T4", 1000, 5),
        RandomTrader("T5", 1000, 5),
        RandomTrader("T6", 1000, 5),
        RandomTrader("T7", 1000, 5),
        RandomTrader("T8", 1000, 5),
        RandomTrader("T9", 1000, 5),
        RandomTrader("T10", 1000, 5)
    ]
}

market_price = 100


market_price = 100

price_history = [market_price]

totaltrades = 0
leftovers = []

for day in range(30):

    orders = leftovers.copy()

    order_id = 1

    for trader in traders.values():

        order = trader.generate_order(
            market_price,
            order_id,
            price_history
        )

        if order:
            orders.append(order)
            order_id += 1
    
    exchange = Exchange()
    leftovers, today_trades = exchange.settle_day(
        orders,
        traders
    )

    if len(today_trades) > 0:
        market_price = (
            sum(trade.price for trade in today_trades)
            / len(today_trades)
        )
        market_price = round(market_price, 2)

    price_history.append(market_price)

    print(
        f"Day{day+1}: "
        f"T={len(today_trades)}, "
        f"Price={market_price}"
    )
    totaltrades += len(today_trades)

print(f"Leftovers: {len(leftovers)}")
print(f"Total trades: {totaltrades}")
print(f"\nPrice history: {price_history}")