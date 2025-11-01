from algopy import ARC4Contract, String, UInt64, Account, Txn, itxn, Global, gtxn
from algopy.arc4 import abimethod


class EventTicket(ARC4Contract):
    def __init__(self) -> None:
        # Global states
        self.event_name = String()
        self.ticket_price = UInt64(0)
        self.tickets_available = UInt64(0)
        self.organizer = Account()

    @abimethod()
    def create_event(self, name: String, price: UInt64, supply: UInt64) -> None:
        """Organizer registers a new event."""
        assert self.event_name == String(), "Event already exists"
        self.event_name = name
        self.ticket_price = price
        self.tickets_available = supply
        self.organizer = Txn.sender

    @abimethod()
    def buy_ticket(self, payment: gtxn.PaymentTransaction) -> None:
        """Allow a user to buy a ticket by sending Algo."""
        assert self.tickets_available > 0, "Tickets sold out"
        assert payment.amount == self.ticket_price, "Incorrect ticket price"
        assert payment.receiver == Global.current_application_address, "Payment must be to app"

        # Transfer Algo payment to organizer
        itxn.Payment(
            receiver=self.organizer,
            amount=self.ticket_price,
            fee=0,
        ).submit()

        # Reduce ticket count
        self.tickets_available -= UInt64(1)

    # @abimethod()
    # def get_event_info(self) -> String:
    #     """Return basic event info."""
        
    #     price_str = String(str(self.ticket_price))
    #     remaining_str = String(str(self.tickets_available))
    #     return (
    #         String("Event: ") + self.event_name
    #         + String(", Price: ") + price_str
    #         + String(", Remaining: ") + remaining_str
    #     )