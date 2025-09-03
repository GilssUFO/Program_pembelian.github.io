import os
from datetime import datetime, timedelta
import json
from prettytable import PrettyTable


class Film:
    def __init__(self, judul, genre, durasi, harga, rating):
        self.judul = judul
        self.genre = genre
        self.durasi = durasi
        self.harga = harga
        self.rating = rating

    def to_dict(self):
        return {
            'judul': self.judul,
            'genre': self.genre,
            'durasi': self.durasi,
            'harga': self.harga,
            'rating': self.rating
        }

class Jadwal:
    def __init__(self, film, tanggal, waktu, studio):
        self.film = film
        self.tanggal = tanggal
        self.waktu = waktu
        self.studio = studio
        self.kursi_tersedia = self._generate_kursi()
        self.kursi_terjual = []

    def _generate_kursi(self):
        kursi = []
        for baris in ['A', 'B', 'C', 'D', 'E', 'F']:
            for nomor in range(1, 11):
                kursi.append(f"{baris}{nomor}")
        return kursi

    def to_dict(self):
        return {
            'film': self.film.to_dict(),
            'tanggal': self.tanggal,
            'waktu': self.waktu,
            'studio': self.studio,
            'kursi_tersedia': self.kursi_tersedia,
            'kursi_terjual': self.kursi_terjual
        }

class Pembelian:
    def __init__(self, jadwal, kursi, nama_pembeli, jumlah_tiket, metode_pembayaran):
        self.jadwal = jadwal
        self.kursi = kursi
        self.nama_pembeli = nama_pembeli
        self.jumlah_tiket = jumlah_tiket
        self.metode_pembayaran = metode_pembayaran
        self.tanggal_pembelian = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.kode_booking = self._generate_kode_booking()
        self.total_harga = jadwal.film.harga * jumlah_tiket

    def _generate_kode_booking(self):
        return f"BK-{datetime.now().strftime('%Y%m%d%H%M%S')}-{self.nama_pembeli[:3].upper()}"

    def to_dict(self):
        return {
            'kode_booking': self.kode_booking,
            'jadwal': self.jadwal.to_dict(),
            'kursi': self.kursi,
            'nama_pembeli': self.nama_pembeli,
            'jumlah_tiket': self.jumlah_tiket,
            'metode_pembayaran': self.metode_pembayaran,
            'tanggal_pembelian': self.tanggal_pembelian,
            'total_harga': self.total_harga
        }

class Bioskop:
    def __init__(self, nama):
        self.nama = nama
        self.daftar_film = []
        self.jadwal_tayang = []
        self.riwayat_pembelian = []
        self.load_data()

    def tambah_film(self, film):
        self.daftar_film.append(film)
        self.save_data()

    def tambah_jadwal(self, jadwal):
        self.jadwal_tayang.append(jadwal)
        self.save_data()

    def beli_tiket(self, index_jadwal, kursi, nama_pembeli, metode_pembayaran):
        if index_jadwal < 0 or index_jadwal >= len(self.jadwal_tayang):
            return None

        jadwal = self.jadwal_tayang[index_jadwal]
        jumlah_tiket = len(kursi)
        
        # Validasi kursi
        for k in kursi:
            if k not in jadwal.kursi_tersedia:
                return None

        pembelian = Pembelian(jadwal, kursi, nama_pembeli, jumlah_tiket, metode_pembayaran)
        
        # Update kursi
        for k in kursi:
            jadwal.kursi_tersedia.remove(k)
            jadwal.kursi_terjual.append(k)
        
        self.riwayat_pembelian.append(pembelian)
        self.save_data()
        return pembelian

    def tampilkan_jadwal(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        table = PrettyTable()
        table.title = f"JADWAL TAYANG - {self.nama.upper()}"
        table.field_names = ["No", "Judul Film", "Genre", "Rating", "Tanggal", "Waktu", "Studio", "Harga", "Kursi Tersedia"]
        
        for i, jadwal in enumerate(self.jadwal_tayang):
            film = jadwal.film
            table.add_row([
                i+1,
                film.judul,
                film.genre,
                film.rating,
                jadwal.tanggal,
                jadwal.waktu,
                jadwal.studio,
                f"Rp{film.harga:,}",
                len(jadwal.kursi_tersedia)
            ])
        
        print(table)

    def tampilkan_kursi_tersedia(self, index_jadwal):
        if index_jadwal < 0 or index_jadwal >= len(self.jadwal_tayang):
            return

        jadwal = self.jadwal_tayang[index_jadwal]
        print("\nKursi Tersedia:")
        
        # Tampilkan layout kursi
        print("   " + " ".join([f"{i:2}" for i in range(1, 11)]))
        for baris in ['A', 'B', 'C', 'D', 'E', 'F']:
            print(f"{baris} ", end="")
            for nomor in range(1, 11):
                kursi = f"{baris}{nomor}"
                if kursi in jadwal.kursi_tersedia:
                    print("[ ]", end="")
                else:
                    print("[X]", end="")
            print()

    def tampilkan_riwayat(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        table = PrettyTable()
        table.title = f"RIWAYAT PEMBELIAN - {self.nama.upper()}"
        table.field_names = [
            "Kode Booking", "Film", "Tanggal Tayang", 
            "Pembeli", "Kursi", "Total", "Metode", "Waktu Beli"
        ]
        
        for pembelian in self.riwayat_pembelian:
            table.add_row([
                pembelian.kode_booking,
                pembelian.jadwal.film.judul,
                f"{pembelian.jadwal.tanggal} {pembelian.jadwal.waktu}",
                pembelian.nama_pembeli,
                ", ".join(pembelian.kursi),
                f"Rp{pembelian.total_harga:,}",
                pembelian.metode_pembayaran,
                pembelian.tanggal_pembelian
            ])
        
        print(table)

    def save_data(self):
        data = {
            'nama': self.nama,
            'daftar_film': [film.to_dict() for film in self.daftar_film],
            'jadwal_tayang': [jadwal.to_dict() for jadwal in self.jadwal_tayang],
            'riwayat_pembelian': [pembelian.to_dict() for pembelian in self.riwayat_pembelian]
        }
        
        with open('bioskop_data.json', 'w') as f:
            json.dump(data, f, indent=4)

    def load_data(self):
        try:
            with open('bioskop_data.json', 'r') as f:
                data = json.load(f)
                self.nama = data['nama']
                
                # Load film
                self.daftar_film = []
                for film_data in data['daftar_film']:
                    self.daftar_film.append(Film(
                        film_data['judul'],
                        film_data['genre'],
                        film_data['durasi'],
                        film_data['harga'],
                        film_data['rating']
                    ))
                
                # Load jadwal
                self.jadwal_tayang = []
                for jadwal_data in data['jadwal_tayang']:
                    film_data = jadwal_data['film']
                    film = Film(
                        film_data['judul'],
                        film_data['genre'],
                        film_data['durasi'],
                        film_data['harga'],
                        film_data['rating']
                    )
                    jadwal = Jadwal(
                        film,
                        jadwal_data['tanggal'],
                        jadwal_data['waktu'],
                        jadwal_data['studio']
                    )
                    jadwal.kursi_tersedia = jadwal_data['kursi_tersedia']
                    jadwal.kursi_terjual = jadwal_data['kursi_terjual']
                    self.jadwal_tayang.append(jadwal)
                
                # Load riwayat pembelian
                self.riwayat_pembelian = []
                for pembelian_data in data.get('riwayat_pembelian', []):
                    jadwal_data = pembelian_data['jadwal']
                    film_data = jadwal_data['film']
                    film = Film(
                        film_data['judul'],
                        film_data['genre'],
                        film_data['durasi'],
                        film_data['harga'],
                        film_data['rating']
                    )
                    jadwal = Jadwal(
                        film,
                        jadwal_data['tanggal'],
                        jadwal_data['waktu'],
                        jadwal_data['studio']
                    )
                    jadwal.kursi_tersedia = jadwal_data['kursi_tersedia']
                    jadwal.kursi_terjual = jadwal_data['kursi_terjual']
                    
                    pembelian = Pembelian(
                        jadwal,
                        pembelian_data['kursi'],
                        pembelian_data['nama_pembeli'],
                        pembelian_data['jumlah_tiket'],
                        pembelian_data['metode_pembayaran']
                    )
                    pembelian.tanggal_pembelian = pembelian_data['tanggal_pembelian']
                    pembelian.kode_booking = pembelian_data['kode_booking']
                    pembelian.total_harga = pembelian_data['total_harga']
                    self.riwayat_pembelian.append(pembelian)
        except FileNotFoundError:
            # File tidak ada, mulai dengan data kosong
            pass

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def tampilkan_menu():
    clear_screen()
    print("====================================")
    print("      SISTEM PEMESANAN TIKET       ")
    print("           CINEMA XXI             ")
    print("====================================")
    print("1. Lihat Jadwal Tayang")
    print("2. Pesan Tiket")
    print("3. Lihat Riwayat Pembelian")
    print("4. Keluar")
    print("====================================")
    return input("Pilih menu (1-4): ")

def main():
    bioskop = Bioskop("Cinema XXI")

    # Inisialisasi data contoh jika tidak ada data
    if not bioskop.daftar_film:
        # Tambahkan film contoh
        film1 = Film("Avengers: Endgame", "Action", 180, 50000, "SU")
        film2 = Film("Frozen 2", "Animation", 104, 40000, "A")
        film3 = Film("Joker", "Drama", 122, 45000, "D")
        film4 = Film("The Batman", "Action", 176, 55000, "R")
        film5 = Film("Karate Kid:Legend", "Action", 120, 60000, "SU")
        film6 = Film("Spiderman: No Way Home", "Action", 148, 70000, "SU")
        film7 = Film("Final Destination", "Horror", 98, 30000, "D")
        
        bioskop.tambah_film(film1)
        bioskop.tambah_film(film2)
        bioskop.tambah_film(film3)
        bioskop.tambah_film(film4)
        bioskop.tambah_film(film5)
        bioskop.tambah_film(film6)
        bioskop.tambah_film(film7)

        # Tambahkan jadwal contoh
        today = datetime.now().strftime("%d/%m/%Y")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%d/%m/%Y")
        
        bioskop.tambah_jadwal(Jadwal(film1, today, "14:00", "Studio 1"))
        bioskop.tambah_jadwal(Jadwal(film2, today, "16:30", "Studio 2"))
        bioskop.tambah_jadwal(Jadwal(film3, today, "19:00", "Studio 3"))
        bioskop.tambah_jadwal(Jadwal(film4, today, "16:30", "Studio 4"))
        bioskop.tambah_jadwal(Jadwal(film5, today, "19:00", "Studio 1"))
        bioskop.tambah_jadwal(Jadwal(film6, tomorrow, "13:00", "Studio 1"))
        bioskop.tambah_jadwal(Jadwal(film7, tomorrow, "16:00", "Studio 2"))
        bioskop.tambah_jadwal(Jadwal(film3, tomorrow, "19:30", "Studio 3"))
        bioskop.tambah_jadwal(Jadwal(film1, tomorrow, "16:00", "Studio 4"))
        bioskop.tambah_jadwal(Jadwal(film5, tomorrow, "19:30", "Studio 2"))
        

    while True:
        pilihan = tampilkan_menu()

        if pilihan == "1":
            bioskop.tampilkan_jadwal()
            input("\nTekan Enter untuk kembali ke menu...")
        
        elif pilihan == "2":
            bioskop.tampilkan_jadwal()
            try:
                index = int(input("\nPilih nomor jadwal: ")) - 1
                if index < 0 or index >= len(bioskop.jadwal_tayang):
                    input("Nomor tidak valid! Tekan Enter untuk melanjutkan...")
                    continue
                
                bioskop.tampilkan_kursi_tersedia(index)
                
                nama = input("\nNama Lengkap: ")
                jumlah_tiket = int(input("Jumlah tiket: "))
                
                kursi = []
                for i in range(jumlah_tiket):
                    kursi.append(input(f"Kursi ke-{i+1} (contoh: A1): ").upper())
                
                print("\nMetode Pembayaran:")
                print("1. Cash")
                print("2. E-Wallet")
                print("3. Transfer Bank")
                print("4. Kartu Kredit/Debit")
                metode_pilihan = input("Pilih metode pembayaran (1-3): ")
                
                metode_map = {
                    "1": "Cash",
                    "2": "E-Wallet",
                    "3": "Transfer Bank",
                    "4": "Kartu Kredit/Debit"   
                }
                metode = metode_map.get(metode_pilihan, "Transfer Bank")
                
                pembelian = bioskop.beli_tiket(index, kursi, nama, metode)
                
                if pembelian:
                    clear_screen()
                    print("\n=== TIKET BERHASIL DIPESAN ===")
                    print(f"Kode Booking: {pembelian.kode_booking}")
                    print(f"Film: {pembelian.jadwal.film.judul}")
                    print(f"Tanggal: {pembelian.jadwal.tanggal} {pembelian.jadwal.waktu}")
                    print(f"Studio: {pembelian.jadwal.studio}")
                    print(f"Kursi: {', '.join(pembelian.kursi)}")
                    print(f"Total Harga: Rp{pembelian.total_harga:,}")
                    print(f"Metode Pembayaran: {pembelian.metode_pembayaran}")
                    print("\nSimpan kode booking Anda untuk keperluan verifikasi!")
                else:
                    print("\nPemesanan gagal! Kursi mungkin sudah dipesan.")
                
                input("\nTekan Enter untuk kembali ke menu...")
            
            except ValueError:
                input("Input tidak valid! Tekan Enter untuk melanjutkan...")
        
        elif pilihan == "3":
            bioskop.tampilkan_riwayat()
            input("\nTekan Enter untuk kembali ke menu...")
        
        elif pilihan == "4":
            print("Terima kasih telah menggunakan layanan kami!")
            break
        
        else:
            input("Pilihan tidak valid! Tekan Enter untuk melanjutkan...")

if __name__ == "__main__":
    main()