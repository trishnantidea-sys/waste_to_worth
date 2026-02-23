import mysql.connector
import os

from lib.auth import login, registrasi
from lib.categories import categories_menu
from lib.config import DB_CONFIG
from lib.transactions import (
    get_user_points,
    list_transactions_for_admin,
    list_user_transactions,
    process_transaction,
)
from lib.waste import admin_waste_menu, user_waste_menu


def menu_awal(cursor, conn):
    print("=" * 50)
    print("\u267B Selamat datang di aplikasi Waste to Worth \u267B")
    print("=" * 50)

    while True:
        print("Pilih menu : ")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        inp = int(input("Masukkan pilihan : "))

        if inp == 1:
            res_login, user_id, name, role = login(cursor)

            if res_login == True:
                return True, user_id, name, role
            else:
                return False, False, False, False
        elif inp == 2:
            res_register = registrasi(cursor, conn)

            if res_register:
                print("Registrasi berhasil. Silahkan login")
        elif inp == 3:
            return "exit", False, False, False
        else:
            print("Pilihan tidak tesedia.")

def menu_after_login(user_id, name, role, cursor, conn):
    print("Anda berhasil Login")
    print("=" * 50)
    print(f"Selamat Datang, {name}!")

    while True:
        print("Pilih menu : ")
        if role == "admin":
            print("1. Waste Post")
            print("2. Transaksi")
            print("3. Kelola Kategori")
            print("4. Logout")
        else:
            print("1. Waste Post")
            print("2. Lihat Poin Saya")
            print("3. Logout")
        try:
            inp_input = input("Masukkan pilihan : ")
            inp = int(inp_input)
        except ValueError:
            os.system("clear")
            print("Input harus berupa angka.")
            continue
        if role == "admin":
            if inp == 1:
                admin_waste_menu(cursor, conn, user_id)
            elif inp == 2:
                while True:
                    print("=" * 50)
                    print("Menu Transaksi")
                    print("=" * 50)
                    print("1. Proses Transaksi")
                    print("2. Lihat Semua Transaksi")
                    print("3. Kembali")
                    try:
                        t_input = input("Masukkan pilihan: ")
                        t_choice = int(t_input)
                    except ValueError:
                        print("Input harus berupa angka.")
                        continue
                    if t_choice == 1:
                        process_transaction(cursor, conn, user_id)
                    elif t_choice == 2:
                        list_transactions_for_admin(cursor)
                    elif t_choice == 3:
                        break
                    else:
                        print("Pilihan tidak tersedia.")
            elif inp == 3:
                categories_menu(cursor, conn)
            elif inp == 4:
                print("Terima kasih")
                break
            else:
                os.system("clear")
                print("Pilihan tidak ada.")
        else:
            if inp == 1:
                user_waste_menu(cursor, conn, user_id)
            elif inp == 2:
                total_points = get_user_points(cursor, user_id)
                print(f"Total poin Anda: {total_points}")
                list_user_transactions(cursor, user_id)
            elif inp == 3:
                print("Terima kasih")
                break
            else:
                os.system("clear")
                print("Pilihan tidak ada.")


if __name__ == "__main__":
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    fail_count = 0
    max_failed = 5
    while True:
        os.system("clear")
        if fail_count >= max_failed:
            print("Login gagal 5x. Harap coba kembali besok!")
            break

        res_menu_awal, user_id, name, role = menu_awal(cursor, conn)

        if res_menu_awal == True:
            menu_after_login(user_id, name, role, cursor, conn)
        elif res_menu_awal == False:
            fail_count += 1
            print(f"Login Gagal! Sisa percobaan {max_failed-fail_count} lagi.")
        else:
            print("Terima kasih")
            break
    cursor.close()
    conn.close()
