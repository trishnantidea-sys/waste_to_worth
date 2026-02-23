def list_transactions_for_admin(cursor):
    cursor.execute(
        """
        SELECT t.id, u.name, c.name, t.final_weight, t.point_earned, t.created_at
        FROM transactions t
        JOIN waste_posts wp ON t.waste_post_id = wp.id
        JOIN users u ON wp.user_id = u.id
        JOIN categories c ON wp.category_id = c.id
        ORDER BY t.created_at DESC
        """
    )
    rows = cursor.fetchall()
    if not rows:
        print("Belum ada transaksi.")
        return
    print("Daftar transaksi:")
    for row in rows:
        trans_id, user_name, category_name, final_weight, point_earned, created_at = row
        created_text = created_at.strftime("%Y-%m-%d %H:%M:%S")
        print(
            f"{trans_id}. User: {user_name}, Kategori: {category_name}, Berat final: {final_weight} kg, Poin: {point_earned}, Tanggal: {created_text}"
        )


def process_transaction(cursor, conn, collector_id):
    from lib.waste import list_open_waste

    list_open_waste(cursor)
    try:
        waste_id_input = input("Pilih ID waste yang akan diproses: ")
        waste_id = int(waste_id_input)
    except ValueError:
        print("ID waste harus berupa angka.")
        return
    cursor.execute(
        """
        SELECT wp.id, wp.user_id, wp.category_id, wp.weight, c.point_per_kg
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
    try:
        final_weight_input = input("Berat final (kg, boleh desimal): ")
        final_weight = float(final_weight_input)
    except ValueError:
        print("Berat final harus berupa angka.")
        return
    if final_weight <= 0:
        print("Berat final harus lebih dari 0.")
        return
    point_per_kg = row[4]
    point_earned = int(final_weight * point_per_kg)
    cursor.execute(
        """
        INSERT INTO transactions (waste_post_id, collector_id, final_weight, point_earned)
        VALUES (%s, %s, %s, %s)
        """,
        (waste_id, collector_id, final_weight, point_earned),
    )
    cursor.execute(
        """
        UPDATE waste_posts
        SET status="picked_up"
        WHERE id=%s
        """,
        (waste_id,),
    )
    conn.commit()
    print(
        f"Transaksi berhasil diproses. Poin yang diperoleh user: {point_earned}."
    )


def get_user_points(cursor, user_id):
    cursor.execute(
        """
        SELECT COALESCE(SUM(t.point_earned), 0)
        FROM transactions t
        JOIN waste_posts wp ON t.waste_post_id = wp.id
        WHERE wp.user_id=%s
        """,
        (user_id,),
    )
    row = cursor.fetchone()
    if row is None:
        return 0
    return row[0]


def list_user_transactions(cursor, user_id):
    cursor.execute(
        """
        SELECT t.id, c.name, t.final_weight, t.point_earned, t.created_at
        FROM transactions t
        JOIN waste_posts wp ON t.waste_post_id = wp.id
        JOIN categories c ON wp.category_id = c.id
        WHERE wp.user_id=%s
        ORDER BY t.created_at DESC
        """
    , (user_id,))
    rows = cursor.fetchall()
    if not rows:
        print("Belum ada transaksi.")
        return
    print("Riwayat transaksi Anda:")
    for row in rows:
        trans_id, category_name, final_weight, point_earned, created_at = row
        created_text = created_at.strftime("%Y-%m-%d %H:%M:%S")
        print(
            f"{trans_id}. Kategori: {category_name}, Berat final: {final_weight} kg, Poin: {point_earned}, Tanggal: {created_text}"
        )
