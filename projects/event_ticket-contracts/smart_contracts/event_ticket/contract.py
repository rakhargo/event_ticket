from algopy import ARC4Contract, GlobalState, BoxMap, UInt64, Account, Txn, gtxn, Global, itxn, Asset, String, subroutine
from algopy.arc4 import abimethod, Struct

class EventData(Struct):
    organizer: Account
    price: UInt64
    supply: UInt64 # Total supply awal
    tickets_available: UInt64 # Stok saat ini
    asa_id: UInt64
    is_active: UInt64 # Flag untuk memastikan Box sudah diinisialisasi

class EventTicket(ARC4Contract):
    def __init__(self) -> None:
        # Global Storage
        self.total_events = GlobalState(UInt64(0)) 

        # BoxMap Storage: Kunci: ASA ID (UInt64), Nilai: EventData
        self.events_data = BoxMap(UInt64, EventData)

    # --- SETUP: ASA CREATION (STEP 1) ---

    @abimethod(allow_actions=['OptIn'])
    def initialize_event_asa(self, name: String, symbol: String, supply: UInt64) -> UInt64:
        """
        [STEP 1] Membuat ASA baru dan mengembalikan ID-nya.
        Membuat Box agar Client tahu Box Reference.
        """
        assert supply > UInt64(0), "Supply harus lebih dari nol"
        
        # 1. Inner Transaction: Buat ASA Tiket Baru
        result = itxn.AssetConfig(
            total=supply,
            asset_name=name,
            unit_name=symbol,
            decimals=UInt64(0),
            clawback=Global.current_application_address, 
            manager=Global.current_application_address, 
            reserve=Global.current_application_address
        ).submit()
        
        new_asa_id = result.created_asset.id
        
        # 2. Inner Transaction: Opt-In Kontrak ke ASA yang baru dibuat (Wajib)
        itxn.AssetTransfer(
            xfer_asset=Asset(new_asa_id),
            asset_receiver=Global.current_application_address,
            asset_amount=0
        ).submit()
        
        # 3. Membuat Box: Menyediakan semua field Struct untuk inisialisasi Box
        # Kunci Box adalah new_asa_id
        event_data = EventData(
            organizer=Txn.sender,
            price=UInt64(0), # Nilai default, diisi di step 2
            supply=supply,  # Stok awal
            tickets_available=supply, # Stok saat ini
            asa_id=new_asa_id,
            is_active=UInt64(0) # Tandai belum aktif
        )
        
        self.events_data[new_asa_id] = event_data.copy()
        
        return new_asa_id

    # --- SETUP: BOX FINALIZATION (STEP 2) ---

    @abimethod
    def finalize_event_box(self, 
                           asa_id: UInt64, 
                           price: UInt64) -> UInt64:
        """
        [STEP 2] Menyelesaikan setup Box dengan data harga.
        Memerlukan ASA ID yang dihasilkan dari STEP 1.
        Klien HARUS menyertakan ASA ID ini di parameter 'boxes' pada App Call.
        """
        
        # 1. Ambil Data Event dari BoxMap (Box sudah dibuat di step 1)
        exists = self.events_data.maybe(asa_id)[1]
        assert exists, "ASA ID belum diinisialisasi oleh initialize_event_asa."
        
        event_data = self.events_data.maybe(asa_id)[0].copy()
        assert event_data.is_active == UInt64(0), "Event sudah diinisialisasi."
        assert event_data.organizer == Txn.sender, "Hanya Organizer yang dapat menyelesaikan inisialisasi."

        # 2. Finalisasi Data Box
        event_data.price = price
        event_data.is_active = UInt64(1) # Tandai sebagai aktif
        
        # 3. Simpan kembali Box yang sudah dimodifikasi
        self.events_data[asa_id] = event_data.copy()
        
        # 4. Update Global State (Hitungan Event)
        self.total_events.value += 1
        
        return asa_id

    # --- TIKET PURCHASING ---

    @abimethod
    def buy_ticket(self, 
                   asa_id: UInt64, 
                   payment: gtxn.PaymentTransaction, 
                   qty: UInt64) -> UInt64:
        """
        Membeli tiket untuk event yang diwakili oleh asa_id.
        Klien HARUS menyertakan ASA ID ini di parameter 'boxes' pada App Call.
        """
        
        # 1. Ambil Data Event dari BoxMap
        exists = self.events_data.maybe(asa_id)[1]
        assert exists, "Event ASA ID tidak ditemukan."
        event_data = self.events_data.maybe(asa_id)[0].copy()
        
        assert event_data.is_active == UInt64(1), "Event belum aktif."
        
        current_supply = event_data.tickets_available
        price = event_data.price
        organizer = event_data.organizer
        
        # 2. Validasi Pembelian
        total_needed = qty * price
        assert current_supply >= qty, "Stok tiket habis."
        assert payment.receiver == Global.current_application_address, "Pembayaran harus ke alamat Platform."
        assert payment.amount == total_needed, "Jumlah pembayaran salah."

        # 3. Inner Transaction: Transfer ALGO ke Organizer
        itxn.Payment(
            receiver=organizer,
            amount=total_needed
        ).submit()

        # 4. Inner Transaction: Transfer ASA Tiket ke Pembeli (Minting)
        itxn.AssetTransfer(
            xfer_asset=Asset(asa_id),
            asset_receiver=Txn.sender, # Pembeli (pengirim Txn group)
            asset_amount=qty
        ).submit()

        # 5. Update Box: Kurangi stok tiket
        event_data.tickets_available -= qty
        self.events_data[asa_id] = event_data.copy()

        return event_data.tickets_available

    # --- TIKET REDEEM (BURN) ---

    @subroutine
    def burn_ticket(self, asset_id: UInt64, amount: UInt64) -> None:
        """
        Membakar ASA menggunakan mekanisme Clawback ke Zero Address.
        """
        zero_address = Global.zero_address
        
        itxn.AssetTransfer(
            xfer_asset=Asset(asset_id),
            asset_amount=amount,
            asset_sender=Global.current_application_address, 
            asset_receiver=zero_address
        ).submit()

    @abimethod
    def redeem_ticket(self, 
                      ticket_xfer: gtxn.AssetTransferTransaction,
                      qty: UInt64) -> String:
        """
        Menggunakan (redeem) tiket. Aset ditransfer ke kontrak, lalu dibakar (burn).
        Klien HARUS menyertakan ASA ID ini di parameter 'boxes' pada App Call.
        """
        
        # 1. Validasi Transfer Tiket ke Kontrak
        ticket_asa_id = ticket_xfer.xfer_asset.id
        
        exists = self.events_data.maybe(ticket_asa_id)[1]
        assert exists, "Tiket event tidak valid atau tidak terdaftar di platform."
        
        event_data = self.events_data.maybe(ticket_asa_id)[0].copy()
        assert event_data.is_active == UInt64(1), "Event belum aktif."


        assert ticket_xfer.asset_receiver == Global.current_application_address, "Penerima aset haruslah Platform ini."
        assert ticket_xfer.asset_amount == qty, "Jumlah redeem tidak sesuai."
        
        # 2. BURN TIKET: Aset sudah di alamat Kontrak, sekarang dibakar.
        self.burn_ticket(ticket_asa_id, qty)
        
        return String("Redeem dan Burn Tiket sukses.")

    # --- VIEW METHODS (Tidak Ada Perubahan) ---
    
    @abimethod
    def get_event_details(self, asa_id: UInt64) -> EventData:
        """Mengembalikan seluruh data Box untuk ASA ID tertentu."""
        exists = self.events_data.maybe(asa_id)[1]
        assert exists, "Event tidak ditemukan."
        event_data = self.events_data.maybe(asa_id)[0].copy()
        return event_data.copy()
j
    @abimethod
    def get_my_events(self) -> UInt64:
        """Contoh view method."""
        return self.total_events.value
