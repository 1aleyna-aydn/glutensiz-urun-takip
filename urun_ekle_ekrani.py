from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QComboBox, QCheckBox, QTextEdit, QPushButton, QFileDialog, QMessageBox
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from models import Urun
from database import VeritabaniYoneticisi


class UrunEkleEkrani(QWidget):
    def __init__(self, db: VeritabaniYoneticisi, geri_don_callback=None):
        super().__init__()
        self.db = db
        self.geri_don_callback = geri_don_callback
        self.secilen_gorsel = ""
        self.arayuz_kur()

    def arayuz_kur(self):
        ana_duzen = QVBoxLayout()

        baslik = QLabel("Yeni Glutensiz Ürün Ekle / Düzenle")
        baslik.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E7D32; margin-bottom: 8px;")
        ana_duzen.addWidget(baslik)

        icerik_duzeni = QHBoxLayout()

        # SOL TARAF: Fotoğraf Alanı
        sol_duzen = QVBoxLayout()
        self.gorsel_onizleme = QLabel("Ürün Görseli Yok")
        self.gorsel_onizleme.setFixedSize(180, 180)
        self.gorsel_onizleme.setAlignment(Qt.AlignCenter)
        self.gorsel_onizleme.setStyleSheet("border: 2px dashed #999; background-color: #f9f9f9; color: #666;")

        gorsel_sec_btn = QPushButton("Fotoğraf Seç")
        gorsel_sec_btn.clicked.connect(self.gorsel_sec)

        sol_duzen.addWidget(self.gorsel_onizleme)
        sol_duzen.addWidget(gorsel_sec_btn)
        sol_duzen.addStretch()

        # SAĞ TARAF: Form Alanları
        sag_duzen = QVBoxLayout()

        self.kategori_combo = QComboBox()
        self.kategori_combo.addItems([
            "Unlu Mamul", "Makarna & Tahıl", "Atıştırmalık",
            "Hazır Yemek", "İçecek", "Sos & Kahvaltılık",
            "Kişisel Bakım / Kozmetik", "Restoran / Kafe"
        ])

        self.urun_adi_input = QLineEdit()
        self.urun_adi_input.setPlaceholderText("Ürün Adı (ör. Karabuğday Ekmeği)")

        self.marka_input = QLineEdit()
        self.marka_input.setPlaceholderText("Marka (ör. Rida, Barilla, Schär)")

        self.mekan_input = QLineEdit()
        self.mekan_input.setPlaceholderText("Market / Mekan (ör. Migros, File, Kütahya Glutensiz Kafe)")

        fiyat_puan_satiri = QHBoxLayout()
        self.fiyat_input = QLineEdit()
        self.fiyat_input.setPlaceholderText("Fiyat (TL) (ör. 85.50)")

        self.puan_combo = QComboBox()
        self.puan_combo.addItems([
            "5 Yıldız ★★★★★",
            "4 Yıldız ★★★★☆",
            "3 Yıldız ★★★☆☆",
            "2 Yıldız ★★☆☆☆",
            "1 Yıldız ★☆☆☆☆"
        ])

        fiyat_puan_satiri.addWidget(self.fiyat_input, 2)
        fiyat_puan_satiri.addWidget(self.puan_combo, 1)

        self.sertifika_check = QCheckBox("Glutensiz Sertifikası / Çapraz Bulaşma Güvencesi Var")
        self.sertifika_check.setChecked(False)

        self.not_input = QTextEdit()
        self.not_input.setPlaceholderText("Ürün hakkında kişisel deneyim ve notlarınızı yazın...")
        self.not_input.setMaximumHeight(75)

        sag_duzen.addWidget(QLabel("Kategori:"))
        sag_duzen.addWidget(self.kategori_combo)
        sag_duzen.addWidget(QLabel("Ürün Adı:"))
        sag_duzen.addWidget(self.urun_adi_input)
        sag_duzen.addWidget(QLabel("Marka:"))
        sag_duzen.addWidget(self.marka_input)
        sag_duzen.addWidget(QLabel("Satın Alınan Market / Mekan:"))
        sag_duzen.addWidget(self.mekan_input)
        sag_duzen.addWidget(QLabel("Fiyat (TL) ve Yıldız Puanı:"))
        sag_duzen.addLayout(fiyat_puan_satiri)
        sag_duzen.addWidget(self.sertifika_check)
        sag_duzen.addWidget(QLabel("Kişisel Not:"))
        sag_duzen.addWidget(self.not_input)

        icerik_duzeni.addLayout(sol_duzen)
        icerik_duzeni.addSpacing(20)
        icerik_duzeni.addLayout(sag_duzen)
        ana_duzen.addLayout(icerik_duzeni)

        alt_duzen = QHBoxLayout()
        alt_duzen.addStretch()

        kaydet_btn = QPushButton("Kaydet")
        kaydet_btn.setStyleSheet("background-color: #2E7D32; color: white; padding: 8px 20px; font-weight: bold;")
        kaydet_btn.clicked.connect(self.urunu_kaydet)

        alt_duzen.addWidget(kaydet_btn)
        ana_duzen.addLayout(alt_duzen)

        self.setLayout(ana_duzen)

    def gorsel_sec(self):
        dosya_yolu, _ = QFileDialog.getOpenFileName(self, "Ürün Fotoğrafı Seç", "", "Resim Dosyaları (*.png *.jpg *.jpeg)")
        if dosya_yolu:
            self.secilen_gorsel = dosya_yolu
            pixmap = QPixmap(dosya_yolu).scaled(180, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.gorsel_onizleme.setPixmap(pixmap)

    def urunu_kaydet(self):
        ad = self.urun_adi_input.text().strip()
        marka = self.marka_input.text().strip()
        mekan = self.mekan_input.text().strip()
        kategori = self.kategori_combo.currentText()
        fiyat_metin = self.fiyat_input.text().strip().replace(",", ".")
        puan_degeri = int(self.puan_combo.currentText()[0])

        if not ad or not marka:
            QMessageBox.warning(self, "Eksik Bilgi", "Ürün adı ve marka alanları boş bırakılamaz!")
            return

        try:
            fiyat = float(fiyat_metin) if fiyat_metin else 0.0
        except ValueError:
            QMessageBox.warning(self, "Geçersiz Değer", "Lütfen fiyat alanına geçerli bir sayı girin!")
            return

        yeni_urun = Urun(
            urun_id=None,
            urun_adi=ad,
            marka=marka,
            kategori=kategori,
            fiyat=fiyat,
            sertifikali_mi=1 if self.sertifika_check.isChecked() else 0,
            notlar=self.not_input.toPlainText().strip(),
            gorsel_yolu=self.secilen_gorsel,
            alisveris_listesinde=0,
            puan=puan_degeri,
            mekan_market=mekan
        )
        self.db.urun_ekle(yeni_urun)
        QMessageBox.information(self, "Başarılı", f"'{ad}' veritabanına kaydedildi!")

        self.urun_adi_input.clear()
        self.marka_input.clear()
        self.mekan_input.clear()
        self.fiyat_input.clear()
        self.not_input.clear()
        self.puan_combo.setCurrentIndex(0)
        self.gorsel_onizleme.setPixmap(QPixmap())
        self.gorsel_onizleme.setText("Ürün Görseli Yok")
        self.secilen_gorsel = ""
