from src.trade import Trade


class Exchange:
    def __init__(self):
        self.next_trade_id = 1

    def settle_day(self, orders, traders):

        waiting_orders = []
        today_trades = []

        for order in orders:

            best_match = None

            for waiting_order in waiting_orders:

                # opposite actions only
                if order.action == waiting_order.action:
                    continue

                # prevent self-trading
                if order.trader_id == waiting_order.trader_id:
                    continue

                # BUY arriving
                if order.action == "BUY":

                    if order.price >= waiting_order.price:

                        if (
                            best_match is None
                            or waiting_order.price < best_match.price
                        ):
                            best_match = waiting_order

                # SELL arriving
                else:

                    if waiting_order.price >= order.price:

                        if (
                            best_match is None
                            or waiting_order.price > best_match.price
                        ):
                            best_match = waiting_order

            if best_match:

                if order.action == "BUY":
                    buyer_id = order.trader_id
                    seller_id = best_match.trader_id

                    buyer_order = order
                    seller_order = best_match

                else:

                    buyer_id = best_match.trader_id
                    seller_id = order.trader_id

                    buyer_order = best_match
                    seller_order = order

                trade = Trade(
                    trade_id=self.next_trade_id,
                    buyer_id=buyer_id,
                    seller_id=seller_id,
                    price=round(best_match.price, 2),
                    quantity=1
                )

                buyer = traders[buyer_id]
                seller = traders[seller_id]

                buyer.cash -= trade.price
                buyer.shares += trade.quantity

                seller.cash += trade.price
                seller.shares -= trade.quantity

                buyer.reserved_cash -= buyer_order.price
                seller.reserved_shares -= seller_order.quantity

                

                today_trades.append(trade)
                self.next_trade_id += 1

                waiting_orders.remove(best_match)

            else:
                waiting_orders.append(order)

        return waiting_orders, today_trades