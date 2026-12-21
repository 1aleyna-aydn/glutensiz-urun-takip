from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QDialog, QFormLayout, QDialogButtonBox,
    QDoubleSpinBox, QSpinBox
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from database import VeritabaniYoneticisi


class UrunDuzenleDialog(QDialog):
    def __init__(self, urun, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ürünü Düzenle")
        self.setFixedWidth(360)
        self.urun = urun

        form = QFormLayout(self)

        self.ad_input = QLineEdit(urun.urun_adi)
        self.marka_input = QLineEdit(urun.marka)
        self.mekan_input = QLineEdit(urun.mekan_market if urun.mekan_market else "")

        self.kategori_combo = QComboBox()
        self.kategori_combo.addItems([
            "Unlu Mamul", "Makarna & Tahıl", "Atıştırmalık",
            "Hazır Yemek", "İçecek", "Sos & Kahvaltılık",
            "Kişisel Bakım / Kozmetik", "Restoran / Kafe"
        ])
        self.kategori_combo.setCurrentText(urun.kategori)

        self.fiyat_spin = QDoubleSpinBox()
        self.fiyat_spin.setRange(0.0, 100000.0)
        self.fiyat_spin.setDecimals(2)
        self.fiyat_spin.setValue(urun.fiyat)

        self.puan_spin = QSpinBox()
        self.puan_spin.setRange(1, 5)
        self.puan_spin.setValue(urun.puan)

        self.not_input = QLineEdit(urun.notlar if urun.notlar else "")

        form.addRow("Kategori:", self.kategori_combo)
        form.addRow("Ürün Adı:", self.ad_input)
        form.addRow("Marka:", self.marka_input)
        form.addRow("Market / Mekan:", self.mekan_input)
        form.addRow("Fiyat (TL):", self.fiyat_spin)
        form.addRow("Yıldız Puanı (1-5):", self.puan_spin)
        form.addRow("Kişisel Not:", self.not_input)

        butonlar = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        butonlar.button(QDialogButtonBox.Save).setText("Kaydet")
        butonlar.button(QDialogButtonBox.Cancel).setText("İptal")
        butonlar.accepted.connect(self.accept)
        butonlar.rejected.connect(self.reject)
        form.addRow(butonlar)


class UrunRehberiEkrani(QWidget):
    def __init__(self, db: VeritabaniYoneticisi):
        super().__init__()
        self.db = db
        self.urunler = []
        self.arayuz_kur()
        self.tabloyu_yenile()

    def arayuz_kur(self):
        ana_duzen = QVBoxLayout()

        baslik = QLabel("Glutensiz Ürün Rehberi ve Listesi")
        baslik.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E7D32; margin-bottom: 8px;")
        ana_duzen.addWidget(baslik)

        filtre_duzeni = QHBoxLayout()
        self.arama_input = QLineEdit()
        self.arama_input.setPlaceholderText("Ürün adı, marka veya market/mekan ara...")
        self.arama_input.textChanged.connect(self.tabloyu_yenile)

        self.kategori_filtre = QComboBox()
        self.kategori_filtre.addItems([
            "Tümü", "Unlu Mamul", "Makarna & Tahıl", "Atıştırmalık",
            "Hazır Yemek", "İçecek", "Sos & Kahvaltılık",
            "Kişisel Bakım / Kozmetik", "Restoran / Kafe"
        ])
        self.kategori_filtre.currentTextChanged.connect(self.tabloyu_yenile)

        self.siralama_combo = QComboBox()
        self.siralama_combo.addItems([
            "Varsayılan",
            "Fiyat: Artan",
            "Fiyat: Azalan",
            "Puan: En Yüksek"
        ])
        self.siralama_combo.currentTextChanged.connect(self.tabloyu_yenile)

        filtre_duzeni.addWidget(self.arama_input, 3)
        filtre_duzeni.addWidget(self.kategori_filtre, 2)
        filtre_duzeni.addWidget(self.siralama_combo, 2)
        ana_duzen.addLayout(filtre_duzeni)

        orta_duzen = QHBoxLayout()

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(7)
        self.tablo.setHorizontalHeaderLabels(["ID", "Kategori", "Ürün Adı", "Marka", "Market / Mekan", "Fiyat (TL)", "Puan"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QTableWidget.SelectRows)
        self.tablo.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tablo.itemSelectionChanged.connect(self.secili_urunu_goster)
        self.tablo.doubleClicked.connect(self.urunu_duzenle)

        sag_duzen = QVBoxLayout()
        self.gorsel_kutu = QLabel("Ürün Seçin")
        self.gorsel_kutu.setFixedSize(185, 165)
        self.gorsel_kutu.setAlignment(Qt.AlignCenter)
        self.gorsel_kutu.setStyleSheet("border: 1px solid #bbb; background-color: #fafafa; color: #666;")

        self.detay_etiketi = QLabel("Mekan: -\nNot: -")
        self.detay_etiketi.setWordWrap(True)
        self.detay_etiketi.setFixedWidth(185)
        self.detay_etiketi.setStyleSheet("font-size: 11px; color: #333;")

        duzenle_btn = QPushButton("✎ Ürünü Düzenle")
        duzenle_btn.setStyleSheet("background-color: #1565C0; color: white; font-weight: bold; padding: 6px;")
        duzenle_btn.clicked.connect(self.urunu_duzenle)

        buton_duzeni = QHBoxLayout()
        sil_btn = QPushButton("X Sil")
        sil_btn.setStyleSheet("background-color: #C62828; color: white; font-weight: bold; padding: 6px;")
        sil_btn.clicked.connect(self.urunu_sil)

        listeye_ekle_btn = QPushButton("✓ Listeye Ekle")
        listeye_ekle_btn.setStyleSheet("background-color: #2E7D32; color: white; font-weight: bold; padding: 6px;")
        listeye_ekle_btn.clicked.connect(self.alisveris_listesine_ekle)

        buton_duzeni.addWidget(sil_btn)
        buton_duzeni.addWidget(listeye_ekle_btn)

        sag_duzen.addWidget(self.gorsel_kutu)
        sag_duzen.addWidget(self.detay_etiketi)
        sag_duzen.addStretch()
        sag_duzen.addWidget(duzenle_btn)
        sag_duzen.addLayout(buton_duzeni)

        orta_duzen.addWidget(self.tablo, 4)
        orta_duzen.addSpacing(12)
        orta_duzen.addLayout(sag_duzen, 1)
        ana_duzen.addLayout(orta_duzen)

        self.setLayout(ana_duzen)

    def tabloyu_yenile(self):
        arama = self.arama_input.text().strip()
        kategori = self.kategori_filtre.currentText()
        siralama = self.siralama_combo.currentText()
        self.urunler = self.db.urunleri_getir(arama, kategori, siralama)

        self.tablo.setRowCount(len(self.urunler))
        for satir, urun in enumerate(self.urunler):
            yildiz_metni = "★" * urun.puan + "☆" * (5 - urun.puan)
            self.tablo.setItem(satir, 0, QTableWidgetItem(str(urun.urun_id)))
            self.tablo.setItem(satir, 1, QTableWidgetItem(urun.kategori))
            self.tablo.setItem(satir, 2, QTableWidgetItem(urun.urun_adi))
            self.tablo.setItem(satir, 3, QTableWidgetItem(urun.marka))
            self.tablo.setItem(satir, 4, QTableWidgetItem(urun.mekan_market if urun.mekan_market else "-"))
            self.tablo.setItem(satir, 5, QTableWidgetItem(f"{urun.fiyat:.2f}"))
            self.tablo.setItem(satir, 6, QTableWidgetItem(yildiz_metni))

    def secili_urunu_goster(self):
        secili = self.tablo.currentRow()
        if 0 <= secili < len(self.urunler):
            urun = self.urunler[secili]
            mekan = urun.mekan_market if urun.mekan_market else "Belirtilmemiş"
            not_bilgi = urun.notlar if urun.notlar else "Yok"
            self.detay_etiketi.setText(f"Market/Mekan: {mekan}\nNot: {not_bilgi}")
            if urun.gorsel_yolu:
                pixmap = QPixmap(urun.gorsel_yolu).scaled(185, 165, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.gorsel_kutu.setPixmap(pixmap)
            else:
                self.gorsel_kutu.setPixmap(QPixmap())
                self.gorsel_kutu.setText("Görsel Yok")

    def urunu_duzenle(self):
        secili = self.tablo.currentRow()
        if secili < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen düzenlemek için tablodan bir ürün seçin.")
            return
        urun = self.urunler[secili]
        pencere = UrunDuzenleDialog(urun, self)
        if pencere.exec_() == QDialog.Accepted:
            yeni_ad = pencere.ad_input.text().strip()
            yeni_marka = pencere.marka_input.text().strip()
            if not yeni_ad or not yeni_marka:
                QMessageBox.warning(self, "Eksik Bilgi", "Ürün adı ve marka boş bırakılamaz!")
                return
            urun.kategori = pencere.kategori_combo.currentText()
            urun.urun_adi = yeni_ad
            urun.marka = yeni_marka
            urun.mekan_market = pencere.mekan_input.text().strip()
            urun.fiyat = pencere.fiyat_spin.value()
            urun.puan = pencere.puan_spin.value()
            urun.notlar = pencere.not_input.text().strip()
            self.db.urun_guncelle(urun)
            self.tabloyu_yenile()
            self.secili_urunu_goster()
            QMessageBox.information(self, "Güncellendi", "Ürün bilgileri başarıyla güncellendi!")

    def urunu_sil(self):
        secili = self.tablo.currentRow()
        if secili < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek için tablodan bir ürün seçin.")
            return
        urun = self.urunler[secili]
        onay = QMessageBox.question(self, "Silme Onayı", f"'{urun.urun_adi}' silinsin mi?")
        if onay == QMessageBox.Yes:
            self.db.urun_sil(urun.urun_id)
            self.tabloyu_yenile()
            self.gorsel_kutu.setPixmap(QPixmap())
            self.gorsel_kutu.setText("Ürün Seçin")

    def alisveris_listesine_ekle(self):
        secili = self.tablo.currentRow()
        if secili < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen alışveriş listesine eklemek için bir ürün seçin.")
            return
        urun = self.urunler[secili]
        self.db.alisveris_durumu_guncelle(urun.urun_id, 1)
        QMessageBox.information(self, "Listeye Eklendi", f"'{urun.urun_adi}' alışveriş listesine eklendi!")