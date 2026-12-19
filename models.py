class Urun:
    def __init__(
        self,
        urun_id,
        urun_adi,
        marka,
        kategori,
        fiyat,
        sertifikali_mi=1,
        notlar="",
        gorsel_yolu="",
        alisveris_listesinde=0,
        puan=5,
        mekan_market=""
    ):
        self.urun_id = urun_id
        self.urun_adi = urun_adi
        self.marka = marka
        self.kategori = kategori
        self.fiyat = fiyat
        self.sertifikali_mi = sertifikali_mi
        self.notlar = notlar
        self.gorsel_yolu = gorsel_yolu
        self.alisveris_listesinde = alisveris_listesinde
        self.puan = puan
        self.mekan_market = mekan_market