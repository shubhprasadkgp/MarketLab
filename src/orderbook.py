class OrderBook:
    def __init__(self):
        self.buy_orders = []
        self.sell_orders = []

    def add_order(self, order):
        if order.action == "BUY":
            self.buy_orders.append(order)
        else:
            self.sell_orders.append(order)