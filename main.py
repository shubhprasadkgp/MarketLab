from src.order import Order
from src.exchange import Exchange
from src.trader import RandomTrader, MomentumTrader, MeanReversionTrader

MAX_ORDER_AGE = 100
INITIAL_CASH = 550
market_price = 100


# final_prices = []
# for i in range(20):

traders = {
    trader.trader_id: trader
    for trader in [
        RandomTrader("T1", INITIAL_CASH, 5),
        RandomTrader("T2", INITIAL_CASH, 5),
        RandomTrader("T3", INITIAL_CASH, 5),
        RandomTrader("T4", INITIAL_CASH, 5),
        RandomTrader("T5", INITIAL_CASH, 5),
        RandomTrader("T6", INITIAL_CASH, 5),
        RandomTrader("T7", INITIAL_CASH, 5),
        RandomTrader("T8", INITIAL_CASH, 5),
        # RandomTrader("T9", INITIAL_CASH, 5),
        # RandomTrader("T10", INITIAL_CASH, 5),
        MomentumTrader("T9", INITIAL_CASH, 5, 5),
        MomentumTrader("T10", INITIAL_CASH, 5, 5),
        MeanReversionTrader("T11", INITIAL_CASH, 5, 5),
        MeanReversionTrader("T12", INITIAL_CASH, 5, 5)
    ]
}




price_history = [market_price]

totaltrades = 0
leftovers = []

exchange = Exchange()

for day in range(100):

    for order in leftovers:
        order.age += 1

    new_leftovers = []

    for order in leftovers:

        if order.age > MAX_ORDER_AGE:

            trader = traders[order.trader_id]

            if order.action == "BUY":
                trader.reserved_cash -= order.price

            else:
                trader.reserved_shares -= order.quantity

        else:
            new_leftovers.append(order)

    leftovers = new_leftovers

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

    # print(
    #     f"Day{day+1}: "
    #     f"T={len(today_trades)}, "
    #     f"Price={market_price}"
    # )
    totaltrades += len(today_trades)

    # for trader in traders.values():
    #     print(
    #         trader.trader_id,
    #         trader.shares
    #     )

# final_prices.append(market_price);

print("final market price:", market_price)

print(f"Leftovers: {len(leftovers)}")
print(f"Total trades: {totaltrades}")
print("\n----- FINAL RESULTS -----")

for trader in traders.values():

    wealth = (
        trader.cash +
        trader.shares * market_price
    )

    net_change = wealth - 1050

    # print(
    #     trader.trader_id,
    #     "Net Change=", round(net_change, 2),
    #     "cash=", round(trader.cash, 2),
    #     "shares=", trader.shares,
    #     "Rcash=", round(trader.reserved_cash, 2),
    #     "Rshares=", trader.reserved_shares
    # )

# print("Average final price:", round(sum(final_prices) / len(final_prices), 2))

random_profit = 0
momentum_profit = 0
mean_reversion_profit = 0

for i in range(1, 9):
    trader = traders[f"T{i}"]
    wealth = trader.cash + trader.shares * market_price
    random_profit += wealth - 1050

for i in range(9, 11):
    trader = traders[f"T{i}"]
    wealth = trader.cash + trader.shares * market_price
    momentum_profit += wealth - 1050

for i in range(11, 13):
    trader = traders[f"T{i}"]
    wealth = trader.cash + trader.shares * market_price
    mean_reversion_profit += wealth - 1050

print("Avg Random:", round(random_profit / 8, 2))
print("Avg Momentum:", round(momentum_profit / 2, 2))
print("Avg Mean Reversion:", round(mean_reversion_profit / 2, 2))