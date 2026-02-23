def list_categories(cursor):
    cursor.execute("SELECT id, name, point_per_kg FROM categories ORDER BY id")
    rows = cursor.fetchall()
    if not rows:
        print("Belum ada kategori.")
        return
    print("Daftar Kategori:")
    for row in rows:
        print(f"{row[0]}. {row[1]} - {row[2]} poin/kg")


def create_category(cursor, conn):
    name = input("Nama kategori: ")
    if name.strip() == "":
        print("Nama kategori tidak boleh kosong.")
        return
    try:
        point_per_kg_input = input("Poin per kg (angka): ")
        point_per_kg = int(point_per_kg_input)
    except ValueError:
        print("Poin per kg harus berupa angka.")
        return
    cursor.execute(
        "INSERT INTO categories (name, point_per_kg) VALUES (%s, %s)",
        (name, point_per_kg),
    )
    conn.commit()
    print("Kategori berhasil ditambahkan.")


def update_category(cursor, conn):
    try:
        category_id_input = input("ID kategori yang akan diubah: ")
        category_id = int(category_id_input)
    except ValueError:
        print("ID kategori harus berupa angka.")
        return
    cursor.execute(
        "SELECT name, point_per_kg FROM categories WHERE id=%s", (category_id,)
    )
    row = cursor.fetchone()
    if row is None:
        print("Kategori tidak ditemukan.")
        return
    current_name, current_point = row
    print(f"Nama saat ini: {current_name}")
    new_name = input("Nama kategori baru (kosong untuk tidak mengubah): ")
    if new_name.strip() == "":
        new_name = current_name
    print(f"Poin per kg saat ini: {current_point}")
    new_point_input = input(
        "Poin per kg baru (kosong untuk tidak mengubah, angka): "
    )
    if new_point_input.strip() == "":
        new_point = current_point
    else:
        try:
            new_point = int(new_point_input)
        except ValueError:
            print("Poin per kg harus berupa angka.")
            return
    cursor.execute(
        "UPDATE categories SET name=%s, point_per_kg=%s WHERE id=%s",
        (new_name, new_point, category_id),
    )
    conn.commit()
    print("Kategori berhasil diubah.")


def delete_category(cursor, conn):
    try:
        category_id_input = input("ID kategori yang akan dihapus: ")
        category_id = int(category_id_input)
    except ValueError:
        print("ID kategori harus berupa angka.")
        return
    cursor.execute("SELECT name FROM categories WHERE id=%s", (category_id,))
    row = cursor.fetchone()
    if row is None:
        print("Kategori tidak ditemukan.")
        return
    name = row[0]
    konfirmasi = input(f"Yakin ingin menghapus kategori '{name}'? (y/n): ")
    if konfirmasi.lower() != "y":
        print("Penghapusan dibatalkan.")
        return
    cursor.execute("DELETE FROM categories WHERE id=%s", (category_id,))
    conn.commit()
    print("Kategori berhasil dihapus.")


def categories_menu(cursor, conn):
    while True:
        print("=" * 50)
        print("Menu Kategori")
        print("=" * 50)
        print("1. Lihat Kategori")
        print("2. Tambah Kategori")
        print("3. Ubah Kategori")
        print("4. Hapus Kategori")
        print("5. Kembali")
        try:
            pilihan_input = input("Masukkan pilihan: ")
            pilihan = int(pilihan_input)
        except ValueError:
            print("Input harus berupa angka.")
            continue
        if pilihan == 1:
            list_categories(cursor)
        elif pilihan == 2:
            create_category(cursor, conn)
        elif pilihan == 3:
            update_category(cursor, conn)
        elif pilihan == 4:
            delete_category(cursor, conn)
        elif pilihan == 5:
            break
        else:
            print("Pilihan tidak tersedia.")
