from dataclasses import dataclass

@dataclass
class Order:
    order_id: int
    trader_id: str
    action: str
    price: float
    quantity: int
    age: int = 0