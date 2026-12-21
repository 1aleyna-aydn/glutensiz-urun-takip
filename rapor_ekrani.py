import csv
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QPushButton, QFileDialog, QMessageBox
)
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen, QFont
from PyQt5.QtCore import Qt, QRectF
from database import VeritabaniYoneticisi


class PastaGrafikWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.veri = {}
        self.renkler = [
            QColor("#2E7D32"), QColor("#1565C0"), QColor("#EF6C00"),
            QColor("#6A1B9A"), QColor("#00838F"), QColor("#C62828"),
            QColor("#AD1457"), QColor("#455A64")
        ]
        self.setMinimumSize(320, 300)

    def veri_guncelle(self, kategori_sayilari):
        self.veri = kategori_sayilari
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        toplam = sum(self.veri.values())
        if toplam == 0:
            painter.setPen(QColor("#666"))
            painter.drawText(self.rect(), Qt.AlignCenter, "Henüz grafik için ürün verisi yok")
            return

        boyut = min(self.width() - 40, self.height() - 140)
        x = (self.width() - boyut) / 2
        daire_alani = QRectF(x, 10, boyut, boyut)

        baslangic_acisi = 0
        for indeks, (kategori, adet) in enumerate(self.veri.items()):
            dilim_acisi = int(round((adet / toplam) * 360 * 16))
            renk = self.renkler[indeks % len(self.renkler)]
            painter.setBrush(QBrush(renk))
            painter.setPen(QPen(Qt.white, 2))
            painter.drawPie(daire_alani, baslangic_acisi, dilim_acisi)
            baslangic_acisi += dilim_acisi

        lejant_y = boyut + 25
        painter.setFont(QFont("Segoe UI", 9))
        for indeks, (kategori, adet) in enumerate(self.veri.items()):
            renk = self.renkler[indeks % len(self.renkler)]
            yuzde = (adet / toplam) * 100
            painter.setBrush(QBrush(renk))
            painter.setPen(Qt.NoPen)
            painter.drawRect(20, int(lejant_y), 12, 12)

            painter.setPen(QColor("#222"))
            painter.drawText(40, int(lejant_y + 11), f"{kategori}: {adet} ürün (%{yuzde:.1f})")
            lejant_y += 18


class RaporVeAlisverisEkrani(QWidget):
    def __init__(self, db: VeritabaniYoneticisi):
        super().__init__()
        self.db = db
        self.arayuz_kur()

    def arayuz_kur(self):
        ana_duzen = QVBoxLayout()

        baslik = QLabel("İstatistikler ve Alışveriş Listesi")
        baslik.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E7D32; margin-bottom: 8px;")
        ana_duzen.addWidget(baslik)

        orta_duzen = QHBoxLayout()

        # SOL TARAF: Pasta Grafiği
        sol_duzen = QVBoxLayout()
        self.ozet_etiket = QLabel("Toplam Kayıtlı Ürün: 0 | Ortalama Fiyat: 0.00 TL")
        self.ozet_etiket.setStyleSheet("font-weight: bold; color: #333; margin-bottom: 5px;")

        self.pasta_grafik = PastaGrafikWidget()

        sol_duzen.addWidget(self.ozet_etiket)
        sol_duzen.addWidget(self.pasta_grafik)

        # SAĞ TARAF: Alışveriş Listesi
        sag_duzen = QVBoxLayout()
        liste_baslik = QLabel("Alışveriş Listesi (Alınanları Kutucuktan İşaretleyin)")
        liste_baslik.setStyleSheet("font-weight: bold; font-size: 14px;")

        self.alisveris_listesi = QListWidget()
        self.alisveris_listesi.itemChanged.connect(self.isaret_degisti)

        buton_satiri = QHBoxLayout()
        secili_cikar_btn = QPushButton("Seçiliyi Listeden Çıkar")
        secili_cikar_btn.clicked.connect(self.seciliyi_cikar)

        alinanlari_sil_btn = QPushButton("İşaretli Alınanları Temizle")
        alinanlari_sil_btn.clicked.connect(self.alinanlari_temizle)

        disa_aktar_btn = QPushButton("Listeyi İndir (CSV)")
        disa_aktar_btn.setStyleSheet("background-color: #2E7D32; color: white; font-weight: bold; padding: 7px;")
        disa_aktar_btn.clicked.connect(self.csv_disa_aktar)

        buton_satiri.addWidget(secili_cikar_btn)
        buton_satiri.addWidget(alinanlari_sil_btn)
        buton_satiri.addWidget(disa_aktar_btn)

        sag_duzen.addWidget(liste_baslik)
        sag_duzen.addWidget(self.alisveris_listesi)
        sag_duzen.addLayout(buton_satiri)

        orta_duzen.addLayout(sol_duzen, 1)
        orta_duzen.addSpacing(15)
        orta_duzen.addLayout(sag_duzen, 1)
        ana_duzen.addLayout(orta_duzen)

        self.setLayout(ana_duzen)

    def ekrani_yenile(self):
        tum_urunler = self.db.urunleri_getir()

        toplam = len(tum_urunler)
        ort_fiyat = (sum(u.fiyat for u in tum_urunler) / toplam) if toplam > 0 else 0.0
        self.ozet_etiket.setText(f"Toplam Kayıtlı Ürün: {toplam} | Ortalama Fiyat: {ort_fiyat:.2f} TL")

        kategori_sayilari = {}
        for u in tum_urunler:
            kategori_sayilari[u.kategori] = kategori_sayilari.get(u.kategori, 0) + 1
        self.pasta_grafik.veri_guncelle(kategori_sayilari)

        self.alisveris_listesi.blockSignals(True)
        self.alisveris_listesi.clear()
        for u in tum_urunler:
            if u.alisveris_listesinde == 1:
                mekan_bilgi = f" [{u.mekan_market}]" if u.mekan_market else ""
                madde = QListWidgetItem(f"{u.marka} - {u.urun_adi}{mekan_bilgi} ({u.fiyat:.2f} TL)")
                madde.setData(Qt.UserRole, u.urun_id)
                madde.setFlags(madde.flags() | Qt.ItemIsUserCheckable)
                madde.setCheckState(Qt.Unchecked)
                self.alisveris_listesi.addItem(madde)
        self.alisveris_listesi.blockSignals(False)

    def isaret_degisti(self, item: QListWidgetItem):
        font = item.font()
        font.setStrikeOut(item.checkState() == Qt.Checked)
        item.setFont(font)

    def seciliyi_cikar(self):
        secili = self.alisveris_listesi.currentItem()
        if not secili:
            QMessageBox.warning(self, "Uyarı", "Lütfen listeden çıkarılacak ürünü seçin.")
            return
        urun_id = secili.data(Qt.UserRole)
        self.db.alisveris_durumu_guncelle(urun_id, 0)
        self.ekrani_yenile()

    def alinanlari_temizle(self):
        temizlenen = 0
        for i in range(self.alisveris_listesi.count()):
            item = self.alisveris_listesi.item(i)
            if item.checkState() == Qt.Checked:
                self.db.alisveris_durumu_guncelle(item.data(Qt.UserRole), 0)
                temizlenen += 1
        if temizlenen == 0:
            QMessageBox.information(self, "Bilgi", "Önce alınan ürünlerin başındaki onay kutusunu işaretleyin.")
        else:
            self.ekrani_yenile()

    def csv_disa_aktar(self):
        if self.alisveris_listesi.count() == 0:
            QMessageBox.warning(self, "Boş Liste", "Dışa aktarılacak alışveriş listesi ürünü bulunmuyor.")
            return

        dosya_yolu, _ = QFileDialog.getSaveFileName(self, "Alışveriş Listesini Kaydet", "alisveris_listesi.csv", "CSV Dosyası (*.csv)")
        if dosya_yolu:
            with open(dosya_yolu, mode="w", newline="", encoding="utf-8-sig") as f:
                yazici = csv.writer(f, delimiter=";")
                yazici.writerow(["Ürün Bilgisi", "Durum"])
                for i in range(self.alisveris_listesi.count()):
                    item = self.alisveris_listesi.item(i)
                    durum = "Alındı" if item.checkState() == Qt.Checked else "Alınacak"
                    yazici.writerow([item.text(), durum])
            QMessageBox.information(self, "Başarılı", "Alışveriş listesi CSV olarak dışa aktarıldı!")