from src.order import Order
from src.exchange import Exchange
from src.trader import Trader


t1 = Trader("T1", "Random", 1000, 5)
t2 = Trader("T2", "Random", 1000, 5)
t3 = Trader("T3", "Random", 1000, 5)
t4 = Trader("T4", "Random", 1000, 5)
t5 = Trader("T5", "Random", 1000, 5)
t6 = Trader("T6", "Random", 1000, 5)
t7 = Trader("T7", "Random", 1000, 5)
t8 = Trader("T8", "Random", 1000, 5)
t9 = Trader("T9", "Random", 1000, 5)
t10 = Trader("T10", "Random", 1000, 5)

traders = {
    "T1": t1,
    "T2": t2,
    "T3": t3,
    "T4": t4,
    "T5": t5,
    "T6": t6,
    "T7": t7,
    "T8": t8,
    "T9": t9,
    "T10": t10
}

market_price = 100


market_price = 100

for day in range(30):

    orders = []

    order_id = 1

    for trader in traders.values():

        order = trader.generate_order(
            market_price,
            order_id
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

    print(
        f"Day{day+1}: "
        f"T={len(today_trades)}, "
        f"Price={market_price}"
    )