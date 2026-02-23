import hashlib
import logging
import os
import re
import pwinput

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "log")
os.makedirs(LOG_DIR, exist_ok=True)

LOGGER = logging.getLogger("waste_to_worth.auth")
if not LOGGER.handlers:
    LOGGER.setLevel(logging.INFO)
    handler = logging.FileHandler(os.path.join(LOG_DIR, "auth.log"))
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)
    LOGGER.addHandler(handler)


def validate_email(email):
    if email == "":
        return False, "Email tidak boleh kosong"

    if email.count("@") != 1:
        return False, "Format Email salah (harus memiliki satu '@')"

    bagian_depan, bagian_belakang = email.split("@")
    huruf_depan = bagian_depan[0:1]
    bagian_domain = bagian_belakang
    bagian = bagian_domain.split(".")
    ekstensi_list = bagian[1:]

    if not huruf_depan.isalnum():
        return False, "Format email harus diawali huruf atau angka"

    if bagian_belakang.count(".") < 1:
        return False, "Format Email harus memiliki ekstensi"

    if bagian_belakang.count(".") > 2:
        return False, "Format Ekstensi maksimal 2 dot"

    is_bagian_depan_valid = bool(re.match(r"^[A-Za-z0-9_.]+$", bagian_depan))
    if is_bagian_depan_valid is False:
        return False, "Format email mengandung karakter tidak valid"

    is_bagian_domain_valid = bool(re.match(r"^[A-Za-z0-9_]+$", bagian_domain.split(".")[0]))
    if is_bagian_domain_valid is False:
        return False, "Format domain mengandung karakter tidak valid"

    for ext in ekstensi_list:
        if not ext.isalpha():
            return False, "Format ekstensi yang anda masukkan salah"
        if len(ext) > 5:
            return False, "Format ekstensi yang anda masukkan salah"

    return True, "Email valid"

def validate_password(password):
    if len(password) < 8:
        return False, "Password minimal 8 karakter"
        
    if not re.search(r"[A-Z]", password):
        return False, "Password harus memiliki setidaknya satu huruf kapital"
    
    if not re.search(r"[a-z]", password):
        return False, "Password harus memiliki setidaknya satu huruf kecil"
    
    if not re.search(r"[0-9]", password):
        return False, "Password harus memiliki setidaknya satu angka"
    
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password harus memiliki setidaknya satu karakter khusus"
    
    return True, "Password valid"

def login(cursor):
    os.system("clear")
    print("=" * 50)
    email = input("Masukkan email : ")
    password = pwinput.pwinput(prompt="Masukkan password: ", mask="*")

    password_hash = hashlib.md5(password.encode()).hexdigest()

    query_check = "SELECT id, name, role FROM users WHERE email=%s AND password=%s"
    cursor.execute(query_check, (email, password_hash))
    row = cursor.fetchone()

    if row is not None:
        user_id, name, role = row
        LOGGER.info("Login berhasil untuk email %s", email)
        return True, user_id, name, role

    LOGGER.warning("Login gagal untuk email %s", email)
    return False, False, False, False

def registrasi(cursor, conn):
    os.system("clear")
    print("=" * 50)
    while True:
        email = input("Masukkan email : ")
        is_valid, msg = validate_email(email)

        if is_valid is False:
            print(msg)
            continue

        password = pwinput.pwinput(prompt="Masukkan password: ", mask="*")
        is_password_valid, msg_pw = validate_password(password)

        if is_password_valid is False:
            print(msg_pw)
            continue

        password_confirm = pwinput.pwinput(prompt="Ulangi password: ", mask="*")
        if password_confirm != password:
            print("Password tidak sama. Silakan ulangi.")
            continue

        query_check = "SELECT * FROM users WHERE email=%s"
        cursor.execute(query_check, (email,))
        results = cursor.fetchall()

        if len(results) > 0:
            print("Email tidak tersedia. coba email lain")
        else:
            password_hash = hashlib.md5(password.encode()).hexdigest()
            name = input("Masukkan nama lengkap : ")
            phone = input("Masukkan nomor HP : ")
            address = input("Masukkan alamat : ")

            query_insert = "INSERT INTO users (email, password, name, phone, address) values (%s, %s, %s, %s, %s)"
            cursor.execute(query_insert, (email, password_hash, name, phone, address))
            conn.commit()
            LOGGER.info("Registrasi user baru %s", email)
            break

    return True
