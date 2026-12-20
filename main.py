import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QStackedWidget, QDialog
)
from PyQt5.QtCore import Qt
from database import VeritabaniYoneticisi
from urun_ekle_ekrani import UrunEkleEkrani
from urun_rehberi import UrunRehberiEkrani
from rapor_ekrani import RaporVeAlisverisEkrani


class KayitPenceresi(QDialog):
    def __init__(self, db: VeritabaniYoneticisi, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Yeni Kullanıcı Kaydı")
        self.setFixedSize(320, 220)
        self.arayuz_kur()

    def arayuz_kur(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        baslik = QLabel("Yeni Hesap Oluştur")
        baslik.setStyleSheet("font-size: 16px; font-weight: bold; color: #2E7D32; margin-bottom: 8px;")
        baslik.setAlignment(Qt.AlignCenter)

        self.yeni_kadi = QLineEdit()
        self.yeni_kadi.setPlaceholderText("Yeni Kullanıcı Adı")
        self.yeni_kadi.setFixedWidth(240)

        self.yeni_sifre = QLineEdit()
        self.yeni_sifre.setPlaceholderText("Şifre Belirleyin")
        self.yeni_sifre.setEchoMode(QLineEdit.Password)
        self.yeni_sifre.setFixedWidth(240)

        kaydet_btn = QPushButton("Kaydı Tamamla")
        kaydet_btn.setFixedWidth(240)
        kaydet_btn.setStyleSheet("background-color: #2E7D32; color: white; padding: 7px; font-weight: bold;")
        kaydet_btn.clicked.connect(self.kayit_ol)

        layout.addWidget(baslik)
        layout.addWidget(self.yeni_kadi)
        layout.addWidget(self.yeni_sifre)
        layout.addWidget(kaydet_btn)
        self.setLayout(layout)

    def kayit_ol(self):
        kadi = self.yeni_kadi.text().strip()
        sifre = self.yeni_sifre.text().strip()

        if not kadi or not sifre:
            QMessageBox.warning(self, "Eksik Bilgi", "Kullanıcı adı ve şifre boş bırakılamaz.")
            return

        if len(sifre) < 4:
            QMessageBox.warning(self, "Zayıf Şifre", "Şifreniz en az 4 karakter olmalıdır.")
            return

        if self.db.kullanici_kaydet(kadi, sifre):
            QMessageBox.information(self, "Başarılı", f"'{kadi}' kullanıcısı oluşturuldu! Şimdi giriş yapabilirsiniz.")
            self.accept()
        else:
            QMessageBox.critical(self, "Kayıt Hatası", "Bu kullanıcı adı zaten kayıtlı, lütfen farklı bir ad deneyin.")


class GirisEkrani(QWidget):
    def __init__(self, db: VeritabaniYoneticisi, basarili_giris_callback):
        super().__init__()
        self.db = db
        self.basarili_giris_callback = basarili_giris_callback
        self.arayuz_kur()

    def arayuz_kur(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        baslik = QLabel("GlutenFreeDesk")
        baslik.setStyleSheet("font-size: 22px; font-weight: bold; color: #2E7D32;")
        baslik.setAlignment(Qt.AlignCenter)

        alt_baslik = QLabel("Kişisel Glutensiz Ürün ve Yaşam Takip Asistanı")
        alt_baslik.setStyleSheet("font-size: 12px; color: #555; margin-bottom: 15px;")
        alt_baslik.setAlignment(Qt.AlignCenter)

        self.kadi_input = QLineEdit()
        self.kadi_input.setPlaceholderText("Kullanıcı Adı (varsayılan: aleyna)")
        self.kadi_input.setFixedWidth(260)

        self.sifre_input = QLineEdit()
        self.sifre_input.setPlaceholderText("Şifre (varsayılan: 1234)")
        self.sifre_input.setEchoMode(QLineEdit.Password)
        self.sifre_input.setFixedWidth(260)

        giris_btn = QPushButton("Giriş Yap")
        giris_btn.setFixedWidth(260)
        giris_btn.setStyleSheet("background-color: #2E7D32; color: white; padding: 8px; font-weight: bold;")
        giris_btn.clicked.connect(self.giris_yap)

        kayit_btn = QPushButton("Hesabın yok mu? Kayıt Ol")
        kayit_btn.setFixedWidth(260)
        kayit_btn.setStyleSheet("background-color: #E8F5E9; color: #2E7D32; padding: 7px; border: 1px solid #2E7D32;")
        kayit_btn.clicked.connect(self.kayit_ekrani_ac)

        layout.addWidget(baslik)
        layout.addWidget(alt_baslik)
        layout.addWidget(self.kadi_input)
        layout.addWidget(self.sifre_input)
        layout.addWidget(giris_btn)
        layout.addWidget(kayit_btn)
        self.setLayout(layout)

    def kayit_ekrani_ac(self):
        pencere = KayitPenceresi(self.db, self)
        pencere.exec_()

    def giris_yap(self):
        kadi = self.kadi_input.text().strip()
        sifre = self.sifre_input.text().strip()

        if not kadi or not sifre:
            QMessageBox.warning(self, "Eksik Bilgi", "Lütfen kullanıcı adı ve şifre alanlarını doldurun.")
            return

        if self.db.giris_kontrol(kadi, sifre):
            self.basarili_giris_callback(kadi)
        else:
            QMessageBox.critical(self, "Hatalı Giriş", "Kullanıcı adı veya şifre yanlış!")


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GlutenFreeDesk - Glutensiz Ürün Asistanı")
        self.setGeometry(200, 150, 920, 580)
        self.db = VeritabaniYoneticisi()

        ana_widget = QWidget()
        self.setCentralWidget(ana_widget)
        ana_duzen = QVBoxLayout(ana_widget)

        self.nav_widget = QWidget()
        nav_duzen = QHBoxLayout(self.nav_widget)
        nav_duzen.setContentsMargins(0, 0, 0, 8)

        btn_ekle = QPushButton("+ Yeni Ürün Ekle")
        btn_rehber = QPushButton("Ürün Rehberi & Arama")
        btn_rapor = QPushButton("Grafik & Alışveriş Listesi")
        btn_cikis = QPushButton("Çıkış Yap")

        for btn in (btn_ekle, btn_rehber, btn_rapor):
            btn.setStyleSheet("padding: 7px 14px; font-weight: bold;")

        btn_cikis.setStyleSheet("padding: 7px 14px; font-weight: bold; background-color: #C62828; color: white;")

        btn_ekle.clicked.connect(lambda: self.ekrana_gec(1))
        btn_rehber.clicked.connect(lambda: self.ekrana_gec(2))
        btn_rapor.clicked.connect(lambda: self.ekrana_gec(3))
        btn_cikis.clicked.connect(self.cikis_yap)

        nav_duzen.addWidget(btn_ekle)
        nav_duzen.addWidget(btn_rehber)
        nav_duzen.addWidget(btn_rapor)
        nav_duzen.addStretch()
        nav_duzen.addWidget(btn_cikis)
        self.nav_widget.hide()

        self.stack = QStackedWidget()
        self.giris_ekrani = GirisEkrani(self.db, self.ana_panele_gec)
        self.urun_ekle_ekrani = UrunEkleEkrani(self.db)
        self.urun_rehberi_ekrani = UrunRehberiEkrani(self.db)
        self.rapor_ekrani = RaporVeAlisverisEkrani(self.db)

        self.stack.addWidget(self.giris_ekrani)
        self.stack.addWidget(self.urun_ekle_ekrani)
        self.stack.addWidget(self.urun_rehberi_ekrani)
        self.stack.addWidget(self.rapor_ekrani)

        ana_duzen.addWidget(self.nav_widget)
        ana_duzen.addWidget(self.stack)

    def ana_panele_gec(self, kullanici_adi):
        self.setWindowTitle(f"GlutenFreeDesk - Hoş Geldin, {kullanici_adi}")
        self.nav_widget.show()
        self.ekrana_gec(2)

    def cikis_yap(self):
        onay = QMessageBox.question(
            self, "Çıkış Yap", "Oturumu kapatıp giriş ekranına dönmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No
        )
        if onay == QMessageBox.Yes:
            self.giris_ekrani.kadi_input.clear()
            self.giris_ekrani.sifre_input.clear()
            self.nav_widget.hide()
            self.setWindowTitle("GlutenFreeDesk - Glutensiz Ürün Asistanı")
            self.stack.setCurrentIndex(0)

    def ekrana_gec(self, indeks):
        if indeks == 2:
            self.urun_rehberi_ekrani.tabloyu_yenile()
        elif indeks == 3:
            self.rapor_ekrani.ekrani_yenile()
        self.stack.setCurrentIndex(indeks)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = AnaPencere()
    pencere.show()
    sys.exit(app.exec_())