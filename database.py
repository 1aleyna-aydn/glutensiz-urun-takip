import sqlite3
from models import Urun


class VeritabaniYoneticisi:
    def __init__(self, db_adi="glutenfreedesk.db"):
        self.db_adi = db_adi
        self.tablolari_olustur()

    def baglanti_al(self):
        return sqlite3.connect(self.db_adi)

    def tablolari_olustur(self):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            imlec.execute("""
                CREATE TABLE IF NOT EXISTS kullanicilar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kullanici_adi TEXT UNIQUE NOT NULL,
                    sifre TEXT NOT NULL
                )
            """)
            imlec.execute("""
                CREATE TABLE IF NOT EXISTS urunler (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    urun_adi TEXT NOT NULL,
                    marka TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    fiyat REAL DEFAULT 0.0,
                    sertifikali_mi INTEGER DEFAULT 0,
                    notlar TEXT,
                    gorsel_yolu TEXT,
                    alisveris_listesinde INTEGER DEFAULT 0,
                    puan INTEGER DEFAULT 5,
                    mekan_market TEXT DEFAULT ''
                )
            """)
            imlec.execute("INSERT OR IGNORE INTO kullanicilar (kullanici_adi, sifre) VALUES (?, ?)", ("aleyna", "1234"))
            conn.commit()

    def giris_kontrol(self, kullanici_adi, sifre):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            imlec.execute(
                "SELECT * FROM kullanicilar WHERE kullanici_adi = ? AND sifre = ?",
                (kullanici_adi, sifre)
            )
            return imlec.fetchone() is not None

    def kullanici_kaydet(self, kullanici_adi, sifre):
        try:
            with self.baglanti_al() as conn:
                imlec = conn.cursor()
                imlec.execute(
                    "INSERT INTO kullanicilar (kullanici_adi, sifre) VALUES (?, ?)",
                    (kullanici_adi, sifre)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def urun_ekle(self, urun: Urun):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            imlec.execute("""
                INSERT INTO urunler (
                    urun_adi, marka, kategori, fiyat, sertifikali_mi,
                    notlar, gorsel_yolu, alisveris_listesinde, puan, mekan_market
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                urun.urun_adi, urun.marka, urun.kategori, urun.fiyat,
                urun.sertifikali_mi, urun.notlar, urun.gorsel_yolu,
                urun.alisveris_listesinde, urun.puan, urun.mekan_market
            ))
            conn.commit()

    def urunleri_getir(self, arama_metni="", kategori_filtre="Tümü", siralama="Varsayılan"):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            sorgu = "SELECT * FROM urunler WHERE 1=1"
            parametreler = []

            if arama_metni:
                sorgu += " AND (urun_adi LIKE ? OR marka LIKE ? OR mekan_market LIKE ?)"
                parametreler.extend([f"%{arama_metni}%", f"%{arama_metni}%", f"%{arama_metni}%"])

            if kategori_filtre and kategori_filtre != "Tümü":
                sorgu += " AND kategori = ?"
                parametreler.append(kategori_filtre)

            if siralama == "Fiyat: Artan":
                sorgu += " ORDER BY fiyat ASC"
            elif siralama == "Fiyat: Azalan":
                sorgu += " ORDER BY fiyat DESC"
            elif siralama == "Puan: En Yüksek":
                sorgu += " ORDER BY puan DESC"
            else:
                sorgu += " ORDER BY id DESC"

            imlec.execute(sorgu, parametreler)
            satirlar = imlec.fetchall()
            return [Urun(*satir) for satir in satirlar]

    def urun_guncelle(self, urun: Urun):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            imlec.execute("""
                UPDATE urunler
                SET urun_adi=?, marka=?, kategori=?, fiyat=?, sertifikali_mi=?,
                    notlar=?, gorsel_yolu=?, puan=?, mekan_market=?
                WHERE id=?
            """, (
                urun.urun_adi, urun.marka, urun.kategori, urun.fiyat,
                urun.sertifikali_mi, urun.notlar, urun.gorsel_yolu,
                urun.puan, urun.mekan_market, urun.urun_id
            ))
            conn.commit()

    def urun_sil(self, urun_id):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            imlec.execute("DELETE FROM urunler WHERE id=?", (urun_id,))
            conn.commit()

    def alisveris_durumu_guncelle(self, urun_id, durum: int):
        with self.baglanti_al() as conn:
            imlec = conn.cursor()
            imlec.execute("UPDATE urunler SET alisveris_listesinde=? WHERE id=?", (durum, urun_id))
            conn.commit()
