from dataclasses import dataclass

@dataclass
class Trade:
    trade_id: int
    buyer_id: str
    seller_id: str
    price: float
    quantity: int

    