from datetime import datetime

from lib.categories import list_categories


def input_waste(cursor, conn, user_id):
    list_categories(cursor)
    try:
        category_id_input = input("Pilih ID kategori: ")
        category_id = int(category_id_input)
    except ValueError:
        print("ID kategori harus berupa angka.")
        return
    cursor.execute("SELECT id FROM categories WHERE id=%s", (category_id,))
    row = cursor.fetchone()
    if row is None:
        print("Kategori tidak ditemukan.")
        return
    try:
        weight_input = input("Berat sampah (kg, boleh desimal): ")
        weight = float(weight_input)
    except ValueError:
        print("Berat harus berupa angka.")
        return
    if weight <= 0:
        print("Berat harus lebih dari 0.")
        return

    date_pickup_input = input(
        "Tanggal pickup (DD-MM-YYYY, kosong jika belum pasti): "
    )
    if date_pickup_input.strip() == "":
        date_pickup = None
    else:
        try:
            date_pickup = datetime.strptime(date_pickup_input.strip(), "%d-%m-%Y")
        except ValueError:
            print("Format tanggal pickup tidak valid. Gunakan format DD-MM-YYYY.")
            return

    if date_pickup is None:
        cursor.execute(
            "INSERT INTO waste_posts (user_id, category_id, weight, status) VALUES (%s, %s, %s, %s)",
            (user_id, category_id, weight, "open"),
        )
    else:
        cursor.execute(
            "INSERT INTO waste_posts (user_id, category_id, weight, status, date_pickup) VALUES (%s, %s, %s, %s, %s)",
            (user_id, category_id, weight, "open", date_pickup),
        )
    conn.commit()
    print("Request pengambilan sampah berhasil dibuat dengan status 'open'.")


def list_user_waste(cursor, user_id):
    cursor.execute(
        """
        SELECT wp.id, c.name, wp.weight, wp.status, wp.date_pickup
        FROM waste_posts wp
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.user_id=%s
        ORDER BY wp.id DESC
        """,
        (user_id,),
    )
    rows = cursor.fetchall()
    if not rows:
        print("Belum ada waste post.")
        return
    print("Waste post Anda:")
    for row in rows:
        waste_id, category_name, weight, status, date_pickup = row
        date_text = date_pickup.strftime("%d-%m-%Y") if date_pickup else "-"
        print(
            f"{waste_id}. Kategori: {category_name}, Berat: {weight} kg, Status: {status}, Tanggal pickup: {date_text}"
        )


def list_open_waste(cursor):
    cursor.execute(
        """
        SELECT wp.id, u.name, c.name, wp.weight, wp.date_pickup, wp.created_at
        FROM waste_posts wp
        JOIN users u ON wp.user_id = u.id
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.status = "open"
        ORDER BY wp.created_at ASC
        """
    )
    rows = cursor.fetchall()
    if not rows:
        print("Tidak ada waste post dengan status 'open'.")
        return
    print("Waste post dengan status 'open':")
    for row in rows:
        waste_id, user_name, category_name, weight, date_pickup, created_at = row
        pickup_text = date_pickup.strftime("%d-%m-%Y") if date_pickup else "-"
        created_text = created_at.strftime("%Y-%m-%d %H:%M:%S")
        print(
            f"{waste_id}. User: {user_name}, Kategori: {category_name}, Berat: {weight} kg, Pickup: {pickup_text}, Dibuat: {created_text}"
        )


def update_user_waste(cursor, conn, user_id):
    list_user_waste(cursor, user_id)
    try:
        waste_id_input = input("ID waste yang akan diubah: ")
        waste_id = int(waste_id_input)
    except ValueError:
        print("ID waste harus berupa angka.")
        return
    cursor.execute(
        """
        SELECT wp.id, c.name, wp.weight
        FROM waste_posts wp
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.id=%s AND wp.user_id=%s AND wp.status="open"
        """,
        (waste_id, user_id),
    )
    row = cursor.fetchone()
    if row is None:
        print("Waste post tidak ditemukan atau tidak berstatus 'open'.")
        return
    current_id, current_category_name, current_weight = row
    print(f"Kategori saat ini: {current_category_name}")
    list_categories(cursor)
    try:
        new_category_id_input = input(
            "ID kategori baru (kosong untuk tidak mengubah): "
        )
    except EOFError:
        return
    if new_category_id_input.strip() == "":
        cursor.execute(
            "SELECT category_id FROM waste_posts WHERE id=%s", (current_id,)
        )
        cat_row = cursor.fetchone()
        if cat_row is None:
            print("Data kategori tidak ditemukan.")
            return
        new_category_id = cat_row[0]
    else:
        try:
            new_category_id = int(new_category_id_input)
        except ValueError:
            print("ID kategori harus berupa angka.")
            return
    print(f"Berat saat ini: {current_weight} kg")
    new_weight_input = input(
        "Berat baru (kg, kosong untuk tidak mengubah, boleh desimal): "
    )
    if new_weight_input.strip() == "":
        new_weight = current_weight
    else:
        try:
            new_weight = float(new_weight_input)
        except ValueError:
            print("Berat harus berupa angka.")
            return
        if new_weight <= 0:
            print("Berat harus lebih dari 0.")
            return
    cursor.execute(
        """
        UPDATE waste_posts
        SET category_id=%s, weight=%s
        WHERE id=%s AND user_id=%s AND status="open"
        """,
        (new_category_id, new_weight, waste_id, user_id),
    )
    conn.commit()
    print("Waste post berhasil diubah.")


def delete_user_waste(cursor, conn, user_id):
    list_user_waste(cursor, user_id)
    try:
        waste_id_input = input("ID waste yang akan dihapus: ")
        waste_id = int(waste_id_input)
    except ValueError:
        print("ID waste harus berupa angka.")
        return
    cursor.execute(
        """
        SELECT wp.id, c.name, wp.weight
        FROM waste_posts wp
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.id=%s AND wp.user_id=%s AND wp.status="open"
        """,
        (waste_id, user_id),
    )
    row = cursor.fetchone()
    if row is None:
        print("Waste post tidak ditemukan atau tidak berstatus 'open'.")
        return
    _, category_name, weight = row
    konfirmasi = input(
        f"Yakin ingin menghapus waste post kategori '{category_name}' dengan berat {weight} kg? (y/n): "
    )
    if konfirmasi.lower() != "y":
        print("Penghapusan dibatalkan.")
        return
    cursor.execute(
        "DELETE FROM waste_posts WHERE id=%s AND user_id=%s AND status='open'",
        (waste_id, user_id),
    )
    conn.commit()
    print("Waste post berhasil dihapus.")


def update_open_waste(cursor, conn):
    list_open_waste(cursor)
    try:
        waste_id_input = input("ID waste yang akan diubah: ")
        waste_id = int(waste_id_input)
    except ValueError:
        print("ID waste harus berupa angka.")
        return
    cursor.execute(
        """
        SELECT wp.id, c.name, wp.weight
        FROM waste_posts wp
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.id=%s AND wp.status="open"
        """,
        (waste_id,),
    )
    row = cursor.fetchone()
    if row is None:
        print("Waste post tidak ditemukan atau tidak berstatus 'open'.")
        return
    current_id, current_category_name, current_weight = row
    print(f"Kategori saat ini: {current_category_name}")
    list_categories(cursor)
    new_category_id_input = input(
        "ID kategori baru (kosong untuk tidak mengubah): "
    )
    if new_category_id_input.strip() == "":
        cursor.execute(
            "SELECT category_id FROM waste_posts WHERE id=%s", (current_id,)
        )
        cat_row = cursor.fetchone()
        if cat_row is None:
            print("Data kategori tidak ditemukan.")
            return
        new_category_id = cat_row[0]
    else:
        try:
            new_category_id = int(new_category_id_input)
        except ValueError:
            print("ID kategori harus berupa angka.")
            return
    print(f"Berat saat ini: {current_weight} kg")
    new_weight_input = input(
        "Berat baru (kg, kosong untuk tidak mengubah, boleh desimal): "
    )
    if new_weight_input.strip() == "":
        new_weight = current_weight
    else:
        try:
            new_weight = float(new_weight_input)
        except ValueError:
            print("Berat harus berupa angka.")
            return
        if new_weight <= 0:
            print("Berat harus lebih dari 0.")
            return
    cursor.execute(
        """
        UPDATE waste_posts
        SET category_id=%s, weight=%s
        WHERE id=%s AND status="open"
        """,
        (new_category_id, new_weight, waste_id),
    )
    conn.commit()
    print("Waste post berhasil diubah.")


def delete_open_waste(cursor, conn):
    list_open_waste(cursor)
    try:
        waste_id_input = input("ID waste yang akan dihapus: ")
        waste_id = int(waste_id_input)
    except ValueError:
        print("ID waste harus berupa angka.")
        return
    cursor.execute(
        """
        SELECT wp.id, u.name, c.name, wp.weight
        FROM waste_posts wp
        JOIN users u ON wp.user_id = u.id
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.id=%s AND wp.status="open"
        """,
        (waste_id,),
    )
    row = cursor.fetchone()
    if row is None:
        print("Waste post tidak ditemukan atau tidak berstatus 'open'.")
        return
    _, user_name, category_name, weight = row
    konfirmasi = input(
        f"Yakin ingin menghapus waste post milik '{user_name}' kategori '{category_name}' dengan berat {weight} kg? (y/n): "
    )
    if konfirmasi.lower() != "y":
        print("Penghapusan dibatalkan.")
        return
    cursor.execute(
        "DELETE FROM waste_posts WHERE id=%s AND status='open'",
        (waste_id,),
    )
    conn.commit()
    print("Waste post berhasil dihapus.")


def user_waste_menu(cursor, conn, user_id):
    while True:
        print("=" * 50)
        print("Menu Waste Post")
        print("=" * 50)
        print("1. Input Waste")
        print("2. Lihat Waste")
        print("3. Ubah Waste (open)")
        print("4. Delete Waste (open)")
        print("5. Kembali")
        try:
            pilihan_input = input("Masukkan pilihan: ")
            pilihan = int(pilihan_input)
        except ValueError:
            print("Input harus berupa angka.")
            continue
        if pilihan == 1:
            input_waste(cursor, conn, user_id)
        elif pilihan == 2:
            list_user_waste(cursor, user_id)
        elif pilihan == 3:
            update_user_waste(cursor, conn, user_id)
        elif pilihan == 4:
            delete_user_waste(cursor, conn, user_id)
        elif pilihan == 5:
            break
        else:
            print("Pilihan tidak tersedia.")


def admin_waste_menu(cursor, conn, admin_id):
    while True:
        print("=" * 50)
        print("Menu Waste Post (Admin)")
        print("=" * 50)
        print("1. Input Waste")
        print("2. Lihat Waste User (open)")
        print("3. Ubah Waste (open)")
        print("4. Delete Waste (open)")
        print("5. Kembali")
        try:
            pilihan_input = input("Masukkan pilihan: ")
            pilihan = int(pilihan_input)
        except ValueError:
            print("Input harus berupa angka.")
            continue
        if pilihan == 1:
            input_waste(cursor, conn, admin_id)
        elif pilihan == 2:
            list_open_waste(cursor)
        elif pilihan == 3:
            update_open_waste(cursor, conn)
        elif pilihan == 4:
            delete_open_waste(cursor, conn)
        elif pilihan == 5:
            break
        else:
            print("Pilihan tidak tersedia.")
