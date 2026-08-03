from database.db import get_db


def create_tables():

    conn = get_db()

    # ---------------- USERS ---------------- #

    conn.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        fullname TEXT NOT NULL,

        email TEXT UNIQUE NOT NULL,

        password TEXT NOT NULL,

        role TEXT NOT NULL
    )
    """)

    # ---------------- OWNER VERIFICATION ---------------- #

    conn.execute("""
    CREATE TABLE IF NOT EXISTS owner_verification(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        owner_id INTEGER UNIQUE,

        citizenship_number TEXT NOT NULL,

        document_image TEXT NOT NULL,

        status TEXT DEFAULT 'pending',

        submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(owner_id)
        REFERENCES users(id)
    )
    """)

    # ---------------- ROOMS ---------------- #

    conn.execute("""
    CREATE TABLE IF NOT EXISTS rooms(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        owner_id INTEGER NOT NULL,

        title TEXT NOT NULL,

        description TEXT NOT NULL,

        location TEXT NOT NULL,

        price REAL NOT NULL,

        image_path TEXT NOT NULL,

        status TEXT DEFAULT 'pending',

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(owner_id)
        REFERENCES users(id)
    )
    """)
    conn.execute("""
CREATE TABLE IF NOT EXISTS favorites(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    room_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(user_id, room_id),

    FOREIGN KEY(user_id) REFERENCES users(id),

    FOREIGN KEY(room_id) REFERENCES rooms(id)
)
""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS                             room_images(

    id INTEGER PRIMARY KEY                                      AUTOINCREMENT,

    room_id INTEGER,

    image_path TEXT,

    is_cover INTEGER DEFAULT 0,

    FOREIGN KEY(room_id)
    REFERENCES rooms(id)
)
""")
    # ---------------- BOOKINGS ---------------- #

    conn.execute("""
    CREATE TABLE IF NOT EXISTS bookings(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    room_id INTEGER NOT NULL,

    user_id INTEGER NOT NULL,

    owner_id INTEGER NOT NULL,

    booking_status TEXT DEFAULT 'pending',

    checkin TEXT,

    checkout TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(room_id) REFERENCES rooms(id),

    FOREIGN KEY(user_id) REFERENCES users(id),

    FOREIGN KEY(owner_id) REFERENCES users(id)
 )
""")

    # ---------------- PAYMENTS ---------------- #

    conn.execute("""
    CREATE TABLE IF NOT EXISTS payments(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        booking_id INTEGER,

        amount REAL,

        payment_method TEXT,

        transaction_id TEXT,

        status TEXT DEFAULT 'pending',

        paid_at TIMESTAMP,

        FOREIGN KEY(booking_id)
        REFERENCES bookings(id)
    )
    """)

    conn.commit()

    conn.close()