import random
import matplotlib.pyplot as plt
from src.exchange import Exchange
from src.trader import RandomTrader, MomentumTrader, MeanReversionTrader, MarketMakerTrader
from src.rl_trader import RLTrader
import pickle
with open("models/qtable.pkl", "rb") as f:
    q_table = pickle.load(f)



plt.ion()
fig, (ax1, ax2) = plt.subplots(
    1,
    2,
    figsize=(13, 7),
    gridspec_kw={"width_ratios": [3, 1]}
)




INITIAL_CASH = 550
INITIAL_SHARES = 5
INITIAL_PRICE = 100
SIMULATION_DAYS = 200
MAX_ORDER_AGE = 20



traders = {
    trader.trader_id: trader
    for trader in [
        RandomTrader("R1", INITIAL_CASH, INITIAL_SHARES),
        RandomTrader("R2", INITIAL_CASH, INITIAL_SHARES),
        RandomTrader("R3", INITIAL_CASH, INITIAL_SHARES),
        RandomTrader("R4", INITIAL_CASH, INITIAL_SHARES),
        MarketMakerTrader("MM1", INITIAL_CASH, INITIAL_SHARES, 0.003),
        MarketMakerTrader("MM2", INITIAL_CASH, INITIAL_SHARES, 0.005),
        MomentumTrader("MT1", INITIAL_CASH, INITIAL_SHARES, 4),
        MomentumTrader("MT2", INITIAL_CASH, INITIAL_SHARES, 8),
        MeanReversionTrader("MR1", INITIAL_CASH, INITIAL_SHARES, 4),
        MeanReversionTrader("MR2", INITIAL_CASH, INITIAL_SHARES, 8),
        RLTrader("RL1", INITIAL_CASH, INITIAL_SHARES)
        # MeanReversionTrader("FairValueTrader1", INITIAL_CASH, INITIAL_SHARES, SIMULATION_DAYS),
        # MeanReversionTrader("FairValueTrader2", INITIAL_CASH, INITIAL_SHARES, SIMULATION_DAYS),
        # MeanReversionTrader("FairValueTrader3", INITIAL_CASH, INITIAL_SHARES, SIMULATION_DAYS),
    ]
}



market_price = 100

price_history = [market_price]
all_trades = []
all_orders = []
rl_trader = traders["RL1"]

rl_trader.q_table = q_table
rl_trader.epsilon = 0

totaltrades = 0
leftovers = []
order_id = 1

exchange = Exchange()


# plt.pause(2)

for day in range(SIMULATION_DAYS):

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

    # if day == 180:
    #     for trader in traders.values():
    #         trader.cash -= 150


    for trader in traders.values():

        trader_orders = trader.generate_orders(
            market_price,
            price_history
        )

        for order in trader_orders:
            order.order_id = order_id
            orders.append(order)
            all_orders.append(order)
            order_id += 1
    
    random.shuffle(orders)

    leftovers, today_trades = exchange.settle_day(
        orders,
        traders
    )

    all_trades.extend(today_trades)

    if len(today_trades) > 0:
        market_price = (
            sum(trade.price for trade in today_trades)
            / len(today_trades)
        )
        market_price = round(market_price, 2)

    price_history.append(market_price)
    ax1.clear()
    
    # 1. Base market line: Sleek slate-gray/dark blue
    ax1.plot(price_history, color='#2c3e50', linewidth=2, alpha=0.85)
    
    # 2. Vertical dashboard line: Subtle tracker guide
    ax1.axvline(x=len(price_history)-1, color='#bdc3c7', linestyle=':', linewidth=1, alpha=0.5)
    
    # 3. The Current Point: Hollow neon-green ring with a solid center (glowing radar)
    ax1.plot(
        len(price_history) - 1, price_history[-1], 
        marker='o', 
        markerfacecolor='#2ecc71',   # Vibrant neon green center
        markeredgecolor='#27ae60',   # Darker green border
        markersize=10, 
        markeredgewidth=2
    )
    
    # Keep your structural configs
    ax1.set_xlim(0, SIMULATION_DAYS)
    ax1.set_ylim(min(95, min(price_history)) - 2, max(105, max(price_history)) + 2)
    ax1.set_title("Market Price Simulation", fontsize=12, fontweight='bold', pad=10)
    ax1.set_xlabel("Day")
    ax1.set_ylabel("Price")
    ax1.axhline(y=INITIAL_PRICE, linestyle="--", color='#e74c3c', alpha=0.5, linewidth=1.2) # Crimson baseline
    ax1.grid(True, linestyle='--', alpha=0.5) # Subtle grid background


    # ------------------ UPDATED LEADERBOARD BLOCK ------------------
    wealth_text = (
        f"== MARKET TERMINAL ==\n"
        f"PRICE:  ${market_price:.2f}\n"
        f"TRADES: {totaltrades}\n"
        f"---------------------\n\n"
        f"LIVE LEADERBOARD:\n\n"
    )

    wealths = []
    for trader in traders.values():
        wealth = (
            trader.cash +
            trader.shares * market_price
        )
        wealths.append((wealth, trader.trader_id))

    # wealths.sort(reverse=True)

    for wealth, trader_id in wealths:
        t = traders[trader_id]
        wealth_text += (
            f"{trader_id:<4} Net Worth: {wealth:.2f}\n"
            f"     Cash={t.cash:.2f}, Shares={t.shares}\n"
            f"     RC={t.reserved_cash:.2f}, RS={t.reserved_shares}\n\n"
        )

    # Clean the axis and update the text frame cleanly
    ax2.clear()
    ax2.axis("off")
    ax2.text(
        0,
        1,
        wealth_text,
        fontsize=7,
        va="top",
        fontfamily="monospace"  # Essential for keeping numeric columns aligned
    )
    # plt.pause(0.05)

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



print(f"Leftovers: {len(leftovers)}")
print(f"Total trades: {totaltrades}")

# for trader in traders.values():

#     wealth = (
#         trader.cash +
#         trader.shares * market_price
#     )

#     net_change = wealth - (INITIAL_CASH + INITIAL_SHARES * INITIAL_PRICE)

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
market_maker_profit = 0

# print("ten day gap price histories:")
# for day in range(10, 101, 10):
#     print(f"Day {day}: {price_history[day]}")

# for i in range(1, 5):
#     trader = traders[f"T{i}"]
#     wealth = trader.cash + trader.shares * market_price
#     random_profit += wealth - (INITIAL_CASH + INITIAL_SHARES * INITIAL_PRICE)

# for i in range(5, 7):
#     trader = traders[f"T{i}"]
#     wealth = trader.cash + trader.shares * market_price
#     market_maker_profit += wealth - (INITIAL_CASH + INITIAL_SHARES * INITIAL_PRICE)

# for i in range(7, 9):
#     trader = traders[f"T{i}"]
#     wealth = trader.cash + trader.shares * market_price
#     momentum_profit += wealth - (INITIAL_CASH + INITIAL_SHARES * INITIAL_PRICE)

# for i in range(9, 11):    s
#     trader = traders[f"T{i}"]
#     wealth = trader.cash + trader.shares * market_price
#     mean_reversion_profit += wealth - (INITIAL_CASH + INITIAL_SHARES * INITIAL_PRICE)

print("PRICE :", market_price)
print("\n----- FINAL RESULTS -----")
print("Avg Random:", round(random_profit / 5, 2))
print("Avg Market Maker:", round(market_maker_profit / 1, 2))
print("Avg Momentum:", round(momentum_profit / 2, 2))
print("Avg Mean Reversion:", round(mean_reversion_profit / 2, 2), "\n")



# # GRAPHING PRICE HISTORY
# import matplotlib.pyplot as plt

# plt.figure(figsize=(10, 5))

# plt.plot(price_history)

# plt.title("ReinforCents Lite Price Evolution")
# plt.xlabel("Day")
# plt.ylabel("Price")

# plt.axhline(
#     y=INITIAL_PRICE,
#     linestyle="--"
# )

# # plt.ylim(90, 110)

# plt.grid(True)

# plt.show()



plt.ioff()
plt.show()