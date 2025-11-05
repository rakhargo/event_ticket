# 🎟️ AlgoTicket: Decentralized Event Ticketing on Algorand



---

## 🚀 Project Description

**AlgoTicket** is a **decentralized event ticketing platform** built on the **Algorand blockchain** using **Algorand Python (AlgoPy)** and **ARC4 Smart Contracts**.

By utilizing Algorand Standard Assets (ASAs) as digital tickets, AlgoTicket eliminates fraud, prevents ticket scalping through controlled distribution (minting/burning), and ensures a transparent, secure, and verifiable ticketing process for both event organizers and attendees.

The platform leverages Algorand's speed and low transaction costs to deliver an efficient dApp experience.

---

## 💡 What It Does

AlgoTicket acts as a **smart contract-powered marketplace and issuance system** for event tickets.

1.  **Event Creation:** An organizer defines a new event, which automatically creates a unique **Algorand Standard Asset (ASA)** to represent the tickets.
2.  **Ticket Sale (Minting):** Attendees purchase tickets (ASAs) directly from the smart contract, paying the organizer in ALGO.
3.  **Ticket Redemption (Burning):** When an attendee uses the ticket at the event, the ASA is 'burned' (sent to the zero address) via the contract's **clawback mechanism**, verifying its use and preventing reuse.

All event details (price, supply, availability) are stored securely on-chain using **Algorand Boxes**.

---

## ✨ Features

This dApp provides a full lifecycle for decentralized event tickets:

| Feature | Description | Smart Contract Method |
| :--- | :--- | :--- |
| **🎫 ASA Ticket Issuance** | Creates a new, unique ASA for each event. The contract holds the necessary `Clawback`, `Manager`, and `Reserve` roles. | `initialize_event_asa` |
| **💰 Price & Supply Setup** | Finalizes the event data (price, initial supply) stored in an Algorand **Box**, activating the event for sale. | `finalize_event_box` |
| **💸 Secure Ticket Purchase** | Allows users to buy tickets by submitting a grouped transaction (Payment + App Call). The contract validates the payment amount and available supply, then **mints** the ticket ASA directly to the buyer. | `buy_ticket` |
| **🔥 Ticket Redemption (Burn)** | Facilitates the secure "use" of a ticket. The attendee transfers the ticket ASA back to the contract, which then uses the `clawback` function to **burn** the ASA, making it unusable again. | `redeem_ticket` |
| **📊 On-Chain Data Storage** | Event-specific data like price, organizer, and remaining supply are stored in a **BoxMap** for easy, secure, and on-chain retrieval. | `get_event_details` |

---

## 🔗 Deployed Smart Contract

This smart contract is deployed on the **Algorand TestNet**.

**Application ID:** `748999190`
**Link:** **[https://lora.algokit.io/testnet/application/748999190](https://lora.algokit.io/testnet/application/748999190)**

---
        self.events_data[asa_id] = event_data.copy()

        return event_data.tickets_available
