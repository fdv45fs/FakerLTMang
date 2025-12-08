"""
SEED DATABASE - Dữ liệu mẫu cho môi trường test thủ công
=========================================================
Dữ liệu được thiết kế theo các use case thực tế:

USERS (5 người):
- admin / 123456 - Quản trị viên (test UC11-13)
- nguyenvana / 123456 - Người dùng có 2 booking hoàn thành, 1 đã hủy
- tranthib / 123456 - Người dùng có 1 booking đang chờ thanh toán
- lethic / 123456 - Người dùng mới, chưa đặt vé
- phamvand / 123456 - Người dùng có 1 booking hoàn thành

FLIGHTS (6 chuyến):
- VN100: SGN -> HAN (Scheduled) - Có ghế trống để test đặt vé
- VN200: HAN -> SGN (Scheduled) - Có ghế trống
- VN300: SGN -> DAD (Scheduled) - Có ghế trống
- VN400: DAD -> PQC (Delayed) - Test thông báo delay
- VN500: HAN -> DAD (Scheduled) - Có ghế trống
- VN600: PQC -> SGN (Cancelled) - Chuyến đã hủy

BOOKING SCENARIOS:
- Booking hoàn thành (CONFIRMED) với payment SUCCESS
- Booking đang chờ (PENDING) chưa thanh toán
- Booking đã hủy (CANCELLED)
"""

import os
import hashlib
from datetime import datetime, timedelta
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# 1. Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")

# 2. Setup Database Connection
engine = create_engine(DATABASE_URL)

# Password hash for "123456" using SHA256
# Trong thực tế nên dùng bcrypt, nhưng để đơn giản cho test thủ công
PASSWORD_HASH = hashlib.sha256("123456".encode()).hexdigest()


def create_tables(connection):
    """Tạo lại toàn bộ tables"""
    print("🗑️  Dropping existing tables...")
    
    drop_statements = [
        "DROP TABLE IF EXISTS SystemLogs CASCADE;",
        "DROP TABLE IF EXISTS Payments CASCADE;",
        "DROP TABLE IF EXISTS Tickets CASCADE;",
        "DROP TABLE IF EXISTS Bookings CASCADE;",
        "DROP TABLE IF EXISTS FlightSeats CASCADE;",
        "DROP TABLE IF EXISTS FlightClasses CASCADE;",
        "DROP TABLE IF EXISTS Notifications CASCADE;",
        "DROP TABLE IF EXISTS Flights CASCADE;",
        "DROP TABLE IF EXISTS Aircrafts CASCADE;",
        "DROP TABLE IF EXISTS Airports CASCADE;",
        "DROP TABLE IF EXISTS Users CASCADE;",
    ]
    
    for stmt in drop_statements:
        connection.execute(text(stmt))

    print("📦 Creating tables...")
    
    create_statements = [
        """
        CREATE TABLE Users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(255) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            full_name VARCHAR(255),
            email VARCHAR(255) NOT NULL,
            phone VARCHAR(50),
            role VARCHAR(50) NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        );
        """,
        """
        CREATE TABLE Airports (
            id SERIAL PRIMARY KEY,
            code VARCHAR(3) UNIQUE,
            name VARCHAR(255),
            city VARCHAR(255)
        );
        """,
        """
        CREATE TABLE Aircrafts (
            id SERIAL PRIMARY KEY,
            model VARCHAR(255),
            total_capacity INTEGER
        );
        """,
        """
        CREATE TABLE Flights (
            id SERIAL PRIMARY KEY,
            flight_code VARCHAR(50) UNIQUE,
            aircraft_id INTEGER REFERENCES Aircrafts(id),
            origin_airport_id INTEGER REFERENCES Airports(id),
            destination_airport_id INTEGER REFERENCES Airports(id),
            departure_time TIMESTAMP,
            arrival_time TIMESTAMP,
            status VARCHAR(50)
        );
        """,
        """
        CREATE TABLE Notifications (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES Users(id),
            title VARCHAR(255),
            message TEXT,
            is_read BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT NOW(),
            related_flight_id INTEGER REFERENCES Flights(id)
        );
        """,
        """
        CREATE TABLE FlightClasses (
            id SERIAL PRIMARY KEY,
            flight_id INTEGER REFERENCES Flights(id),
            class_type VARCHAR(50),
            price DECIMAL(15, 2),
            total_seats INTEGER,
            booked_seats INTEGER DEFAULT 0,
            info TEXT
        );
        """,
        """
        CREATE TABLE FlightSeats (
            id SERIAL PRIMARY KEY,
            seat_number VARCHAR(10),
            class_type_id INTEGER REFERENCES FlightClasses(id),
            status VARCHAR(50) DEFAULT 'AVAILABLE',
            info TEXT
        );
        """,
        """
        CREATE TABLE Bookings (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES Users(id),
            booking_date TIMESTAMP,
            total_amount DECIMAL(15, 2),
            status VARCHAR(50) DEFAULT 'PENDING',
            booking_reference VARCHAR(50) UNIQUE
        );
        """,
        """
        CREATE TABLE Tickets (
            id SERIAL PRIMARY KEY,
            booking_id INTEGER REFERENCES Bookings(id),
            flight_seat_id INTEGER REFERENCES FlightSeats(id),
            passenger_name VARCHAR(255),
            passenger_ic_number VARCHAR(50),
            ticket_number VARCHAR(50) UNIQUE,
            status VARCHAR(50) DEFAULT 'ACTIVE'
        );
        """,
        """
        CREATE TABLE Payments (
            id SERIAL PRIMARY KEY,
            booking_id INTEGER REFERENCES Bookings(id),
            transaction_date TIMESTAMP,
            transaction_id VARCHAR(255),
            amount DECIMAL(15, 2),
            status VARCHAR(50)
        );
        """,
        """
        CREATE TABLE SystemLogs (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES Users(id),
            action_type VARCHAR(255),
            details TEXT,
            timestamp TIMESTAMP
        );
        """
    ]

    for stmt in create_statements:
        connection.execute(text(stmt))
    print("✅ Tables created successfully.")


def seed_users(connection):
    """
    Tạo 5 người dùng:
    - 1 Admin (test UC11-13)
    - 4 Users với các trạng thái booking khác nhau
    """
    print("\n👥 Seeding Users...")
    
    users = [
        {
            "username": "admin",
            "password_hash": PASSWORD_HASH,
            "full_name": "Nguyễn Quản Trị",
            "email": "admin@airline.vn",
            "phone": "0901000001",
            "role": "ADMIN"
        },
        {
            "username": "nguyenvana",
            "password_hash": PASSWORD_HASH,
            "full_name": "Nguyễn Văn A",
            "email": "nguyenvana@gmail.com",
            "phone": "0901000002",
            "role": "USER"
        },
        {
            "username": "tranthib",
            "password_hash": PASSWORD_HASH,
            "full_name": "Trần Thị B",
            "email": "tranthib@gmail.com",
            "phone": "0901000003",
            "role": "USER"
        },
        {
            "username": "lethic",
            "password_hash": PASSWORD_HASH,
            "full_name": "Lê Thị C",
            "email": "lethic@gmail.com",
            "phone": "0901000004",
            "role": "USER"
        },
        {
            "username": "phamvand",
            "password_hash": PASSWORD_HASH,
            "full_name": "Phạm Văn D",
            "email": "phamvand@gmail.com",
            "phone": "0901000005",
            "role": "USER"
        },
    ]
    
    for user in users:
        connection.execute(
            text("""INSERT INTO Users (username, password_hash, full_name, email, phone, role) 
                    VALUES (:username, :password_hash, :full_name, :email, :phone, :role)"""),
            user
        )
    
    print(f"   ✅ Created {len(users)} users")
    print("   📝 Login credentials: username / 123456")


def seed_airports(connection):
    """Tạo 5 sân bay Việt Nam"""
    print("\n🛫 Seeding Airports...")
    
    airports = [
        {"code": "SGN", "name": "Sân bay Quốc tế Tân Sơn Nhất", "city": "TP. Hồ Chí Minh"},
        {"code": "HAN", "name": "Sân bay Quốc tế Nội Bài", "city": "Hà Nội"},
        {"code": "DAD", "name": "Sân bay Quốc tế Đà Nẵng", "city": "Đà Nẵng"},
        {"code": "PQC", "name": "Sân bay Quốc tế Phú Quốc", "city": "Phú Quốc"},
        {"code": "CXR", "name": "Sân bay Quốc tế Cam Ranh", "city": "Nha Trang"},
    ]
    
    connection.execute(
        text("INSERT INTO Airports (code, name, city) VALUES (:code, :name, :city)"),
        airports
    )
    print(f"   ✅ Created {len(airports)} airports: SGN, HAN, DAD, PQC, CXR")


def seed_aircrafts(connection):
    """Tạo 3 loại máy bay"""
    print("\n✈️  Seeding Aircrafts...")
    
    aircrafts = [
        {"model": "Airbus A321", "total_capacity": 184},
        {"model": "Boeing 787-9", "total_capacity": 274},
        {"model": "ATR 72", "total_capacity": 68},
    ]
    
    connection.execute(
        text("INSERT INTO Aircrafts (model, total_capacity) VALUES (:model, :total_capacity)"),
        aircrafts
    )
    print(f"   ✅ Created {len(aircrafts)} aircraft types")


def seed_flights(connection):
    """
    Tạo 6 chuyến bay với các trạng thái khác nhau:
    - SCHEDULED: Đang hoạt động, có thể đặt vé
    - DELAYED: Bị delay (test thông báo UC10)
    - CANCELLED: Đã hủy
    """
    print("\n🛩️  Seeding Flights...")
    
    # Lấy base date (ngày mai)
    tomorrow = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    
    flights = [
        # Chuyến 1: SGN -> HAN (sáng) - Scheduled
        {
            "flight_code": "VN100",
            "aircraft_id": 1,  # Airbus A321
            "origin_airport_id": 1,  # SGN
            "destination_airport_id": 2,  # HAN
            "departure_time": tomorrow + timedelta(hours=7),  # 07:00
            "arrival_time": tomorrow + timedelta(hours=9, minutes=10),  # 09:10
            "status": "SCHEDULED"
        },
        # Chuyến 2: HAN -> SGN (chiều) - Scheduled
        {
            "flight_code": "VN200",
            "aircraft_id": 1,
            "origin_airport_id": 2,  # HAN
            "destination_airport_id": 1,  # SGN
            "departure_time": tomorrow + timedelta(hours=14),  # 14:00
            "arrival_time": tomorrow + timedelta(hours=16, minutes=10),  # 16:10
            "status": "SCHEDULED"
        },
        # Chuyến 3: SGN -> DAD (sáng) - Scheduled
        {
            "flight_code": "VN300",
            "aircraft_id": 2,  # Boeing 787
            "origin_airport_id": 1,  # SGN
            "destination_airport_id": 3,  # DAD
            "departure_time": tomorrow + timedelta(hours=8, minutes=30),  # 08:30
            "arrival_time": tomorrow + timedelta(hours=9, minutes=50),  # 09:50
            "status": "SCHEDULED"
        },
        # Chuyến 4: DAD -> PQC (trưa) - DELAYED (test UC10)
        {
            "flight_code": "VN400",
            "aircraft_id": 3,  # ATR 72
            "origin_airport_id": 3,  # DAD
            "destination_airport_id": 4,  # PQC
            "departure_time": tomorrow + timedelta(hours=12),  # 12:00
            "arrival_time": tomorrow + timedelta(hours=13, minutes=30),  # 13:30
            "status": "DELAYED"
        },
        # Chuyến 5: HAN -> DAD (tối) - Scheduled
        {
            "flight_code": "VN500",
            "aircraft_id": 1,
            "origin_airport_id": 2,  # HAN
            "destination_airport_id": 3,  # DAD
            "departure_time": tomorrow + timedelta(hours=18),  # 18:00
            "arrival_time": tomorrow + timedelta(hours=19, minutes=20),  # 19:20
            "status": "SCHEDULED"
        },
        # Chuyến 6: PQC -> SGN - CANCELLED (test hiển thị)
        {
            "flight_code": "VN600",
            "aircraft_id": 3,
            "origin_airport_id": 4,  # PQC
            "destination_airport_id": 1,  # SGN
            "departure_time": tomorrow + timedelta(hours=15),  # 15:00
            "arrival_time": tomorrow + timedelta(hours=16, minutes=15),  # 16:15
            "status": "CANCELLED"
        },
    ]
    
    for flight in flights:
        connection.execute(
            text("""INSERT INTO Flights (flight_code, aircraft_id, origin_airport_id, destination_airport_id, 
                    departure_time, arrival_time, status) 
                    VALUES (:flight_code, :aircraft_id, :origin_airport_id, :destination_airport_id,
                    :departure_time, :arrival_time, :status)"""),
            flight
        )
    
    print(f"   ✅ Created {len(flights)} flights:")
    print("      - VN100: SGN→HAN (SCHEDULED)")
    print("      - VN200: HAN→SGN (SCHEDULED)")
    print("      - VN300: SGN→DAD (SCHEDULED)")
    print("      - VN400: DAD→PQC (DELAYED) - Test thông báo")
    print("      - VN500: HAN→DAD (SCHEDULED)")
    print("      - VN600: PQC→SGN (CANCELLED)")


def seed_flight_classes_and_seats(connection):
    """
    Tạo hạng vé (Economy/Business) và ghế ngồi cho mỗi chuyến bay
    Số ghế vừa phải để dễ test:
    - Economy: 12 ghế (2 hàng x 6 ghế: A,B,C,D,E,F)
    - Business: 4 ghế (1 hàng x 4 ghế: A,C,D,F)
    """
    print("\n💺 Seeding Flight Classes & Seats...")
    
    # Giá vé theo chặng (VND)
    prices = {
        1: {"economy": 1500000, "business": 4500000},   # VN100: SGN-HAN
        2: {"economy": 1500000, "business": 4500000},   # VN200: HAN-SGN
        3: {"economy": 900000, "business": 2700000},    # VN300: SGN-DAD
        4: {"economy": 750000, "business": 2250000},    # VN400: DAD-PQC
        5: {"economy": 800000, "business": 2400000},    # VN500: HAN-DAD
        6: {"economy": 850000, "business": 2550000},    # VN600: PQC-SGN
    }
    
    flight_ids = [row[0] for row in connection.execute(text("SELECT id FROM Flights ORDER BY id")).fetchall()]
    
    for flight_id in flight_ids:
        # Economy class
        connection.execute(
            text("""INSERT INTO FlightClasses (flight_id, class_type, price, total_seats, booked_seats, info) 
                    VALUES (:flight_id, 'ECONOMY', :price, 12, 0, 'Hạng phổ thông - Hành lý xách tay 7kg')"""),
            {"flight_id": flight_id, "price": prices[flight_id]["economy"]}
        )
        eco_class_id = connection.execute(
            text("SELECT id FROM FlightClasses WHERE flight_id = :fid AND class_type = 'ECONOMY'"),
            {"fid": flight_id}
        ).scalar()
        
        # Business class
        connection.execute(
            text("""INSERT INTO FlightClasses (flight_id, class_type, price, total_seats, booked_seats, info) 
                    VALUES (:flight_id, 'BUSINESS', :price, 4, 0, 'Hạng thương gia - Hành lý 30kg, Phòng chờ VIP')"""),
            {"flight_id": flight_id, "price": prices[flight_id]["business"]}
        )
        biz_class_id = connection.execute(
            text("SELECT id FROM FlightClasses WHERE flight_id = :fid AND class_type = 'BUSINESS'"),
            {"fid": flight_id}
        ).scalar()
        
        # Tạo ghế Economy (2 hàng, 6 cột)
        eco_seats = []
        for row in range(1, 3):  # Hàng 1-2
            for col in ['A', 'B', 'C', 'D', 'E', 'F']:
                eco_seats.append({
                    "seat_number": f"{row}{col}",
                    "class_type_id": eco_class_id,
                    "status": "AVAILABLE"
                })
        connection.execute(
            text("INSERT INTO FlightSeats (seat_number, class_type_id, status) VALUES (:seat_number, :class_type_id, :status)"),
            eco_seats
        )
        
        # Tạo ghế Business (1 hàng, 4 cột - không có B, E)
        biz_seats = []
        for col in ['A', 'C', 'D', 'F']:
            biz_seats.append({
                "seat_number": f"B{col}",  # Business row
                "class_type_id": biz_class_id,
                "status": "AVAILABLE"
            })
        connection.execute(
            text("INSERT INTO FlightSeats (seat_number, class_type_id, status) VALUES (:seat_number, :class_type_id, :status)"),
            biz_seats
        )
    
    print(f"   ✅ Created classes and seats for {len(flight_ids)} flights")
    print("      - Each flight: 12 Economy seats + 4 Business seats")


def seed_bookings_and_tickets(connection):
    """
    Tạo các booking mẫu theo kịch bản test:
    
    1. nguyenvana (user_id=2):
       - Booking 1: CONFIRMED, 2 vé VN100 (đã thanh toán)
       - Booking 2: CONFIRMED, 1 vé VN300 (đã thanh toán)
       - Booking 3: CANCELLED (đã hủy)
       
    2. tranthib (user_id=3):
       - Booking 4: PENDING (đang chờ thanh toán) - Test UC07
       
    3. phamvand (user_id=5):
       - Booking 5: CONFIRMED, 1 vé VN200 (đã thanh toán)
    """
    print("\n📋 Seeding Bookings & Tickets...")
    
    booking_date = datetime.now() - timedelta(days=2)
    
    # ==========================================
    # BOOKING 1: nguyenvana đặt 2 vé VN100 (CONFIRMED)
    # ==========================================
    connection.execute(
        text("""INSERT INTO Bookings (user_id, booking_date, total_amount, status, booking_reference) 
                VALUES (2, :date, 3000000, 'CONFIRMED', 'BK001')"""),
        {"date": booking_date}
    )
    
    # Lấy seat IDs cho VN100 Economy (flight_id=1)
    vn100_eco_seats = connection.execute(
        text("""SELECT fs.id FROM FlightSeats fs 
                JOIN FlightClasses fc ON fs.class_type_id = fc.id 
                WHERE fc.flight_id = 1 AND fc.class_type = 'ECONOMY' 
                ORDER BY fs.id LIMIT 2""")
    ).fetchall()
    
    # Vé 1 cho nguyenvana
    connection.execute(
        text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                VALUES (1, :seat_id, 'Nguyễn Văn A', '001099012345', 'TKT-00001', 'ACTIVE')"""),
        {"seat_id": vn100_eco_seats[0][0]}
    )
    # Vé 2 cho vợ
    connection.execute(
        text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                VALUES (1, :seat_id, 'Nguyễn Thị Vợ', '001099012346', 'TKT-00002', 'ACTIVE')"""),
        {"seat_id": vn100_eco_seats[1][0]}
    )
    
    # Cập nhật trạng thái ghế
    connection.execute(
        text("UPDATE FlightSeats SET status = 'BOOKED' WHERE id IN (:s1, :s2)"),
        {"s1": vn100_eco_seats[0][0], "s2": vn100_eco_seats[1][0]}
    )
    
    # Cập nhật số ghế đã đặt
    connection.execute(
        text("UPDATE FlightClasses SET booked_seats = booked_seats + 2 WHERE flight_id = 1 AND class_type = 'ECONOMY'")
    )
    
    # Payment cho Booking 1
    connection.execute(
        text("""INSERT INTO Payments (booking_id, transaction_date, transaction_id, amount, status)
                VALUES (1, :date, 'TXN-001-SUCCESS', 3000000, 'SUCCESS')"""),
        {"date": booking_date + timedelta(minutes=5)}
    )
    
    print("   📌 Booking 1: nguyenvana - 2 vé VN100 (CONFIRMED)")
    
    # ==========================================
    # BOOKING 2: nguyenvana đặt 1 vé VN300 Business (CONFIRMED)
    # ==========================================
    connection.execute(
        text("""INSERT INTO Bookings (user_id, booking_date, total_amount, status, booking_reference) 
                VALUES (2, :date, 2700000, 'CONFIRMED', 'BK002')"""),
        {"date": booking_date + timedelta(hours=3)}
    )
    
    # Lấy seat ID cho VN300 Business (flight_id=3)
    vn300_biz_seat = connection.execute(
        text("""SELECT fs.id FROM FlightSeats fs 
                JOIN FlightClasses fc ON fs.class_type_id = fc.id 
                WHERE fc.flight_id = 3 AND fc.class_type = 'BUSINESS' 
                ORDER BY fs.id LIMIT 1""")
    ).scalar()
    
    connection.execute(
        text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                VALUES (2, :seat_id, 'Nguyễn Văn A', '001099012345', 'TKT-00003', 'ACTIVE')"""),
        {"seat_id": vn300_biz_seat}
    )
    
    connection.execute(
        text("UPDATE FlightSeats SET status = 'BOOKED' WHERE id = :sid"),
        {"sid": vn300_biz_seat}
    )
    
    connection.execute(
        text("UPDATE FlightClasses SET booked_seats = booked_seats + 1 WHERE flight_id = 3 AND class_type = 'BUSINESS'")
    )
    
    connection.execute(
        text("""INSERT INTO Payments (booking_id, transaction_date, transaction_id, amount, status)
                VALUES (2, :date, 'TXN-002-SUCCESS', 2700000, 'SUCCESS')"""),
        {"date": booking_date + timedelta(hours=3, minutes=5)}
    )
    
    print("   📌 Booking 2: nguyenvana - 1 vé VN300 Business (CONFIRMED)")
    
    # ==========================================
    # BOOKING 3: nguyenvana có 1 booking đã HỦY (VN200)
    # ==========================================
    connection.execute(
        text("""INSERT INTO Bookings (user_id, booking_date, total_amount, status, booking_reference) 
                VALUES (2, :date, 1500000, 'CANCELLED', 'BK003')"""),
        {"date": booking_date - timedelta(days=5)}
    )
    
    # Lấy seat ID cho VN200 Economy
    vn200_eco_seat = connection.execute(
        text("""SELECT fs.id FROM FlightSeats fs 
                JOIN FlightClasses fc ON fs.class_type_id = fc.id 
                WHERE fc.flight_id = 2 AND fc.class_type = 'ECONOMY' 
                ORDER BY fs.id LIMIT 1""")
    ).scalar()
    
    connection.execute(
        text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                VALUES (3, :seat_id, 'Nguyễn Văn A', '001099012345', 'TKT-00004', 'CANCELLED')"""),
        {"seat_id": vn200_eco_seat}
    )
    # Ghế đã được hoàn lại (AVAILABLE) vì booking bị hủy
    
    connection.execute(
        text("""INSERT INTO Payments (booking_id, transaction_date, transaction_id, amount, status)
                VALUES (3, :date, 'TXN-003-REFUNDED', 1500000, 'REFUNDED')"""),
        {"date": booking_date - timedelta(days=4)}
    )
    
    print("   📌 Booking 3: nguyenvana - 1 vé VN200 (CANCELLED - đã hoàn tiền)")
    
    # ==========================================
    # BOOKING 4: tranthib đặt vé nhưng CHƯA THANH TOÁN (PENDING)
    # ==========================================
    connection.execute(
        text("""INSERT INTO Bookings (user_id, booking_date, total_amount, status, booking_reference) 
                VALUES (3, :date, 900000, 'PENDING', 'BK004')"""),
        {"date": datetime.now() - timedelta(hours=1)}
    )
    
    # Lấy seat ID cho VN300 Economy
    vn300_eco_seat = connection.execute(
        text("""SELECT fs.id FROM FlightSeats fs 
                JOIN FlightClasses fc ON fs.class_type_id = fc.id 
                WHERE fc.flight_id = 3 AND fc.class_type = 'ECONOMY' 
                ORDER BY fs.id LIMIT 1""")
    ).scalar()
    
    connection.execute(
        text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                VALUES (4, :seat_id, 'Trần Thị B', '001099054321', 'TKT-00005', 'ACTIVE')"""),
        {"seat_id": vn300_eco_seat}
    )
    
    # Ghế đang LOCKED (chờ thanh toán)
    connection.execute(
        text("UPDATE FlightSeats SET status = 'LOCKED' WHERE id = :sid"),
        {"sid": vn300_eco_seat}
    )
    
    # Chưa có payment record (pending)
    print("   📌 Booking 4: tranthib - 1 vé VN300 (PENDING - chờ thanh toán)")
    
    # ==========================================
    # BOOKING 5: phamvand đặt 1 vé VN200 (CONFIRMED)
    # ==========================================
    connection.execute(
        text("""INSERT INTO Bookings (user_id, booking_date, total_amount, status, booking_reference) 
                VALUES (5, :date, 1500000, 'CONFIRMED', 'BK005')"""),
        {"date": booking_date + timedelta(days=1)}
    )
    
    # Lấy seat ID cho VN200 Economy (khác với seat đã hủy của nguyenvana)
    vn200_eco_seat2 = connection.execute(
        text("""SELECT fs.id FROM FlightSeats fs 
                JOIN FlightClasses fc ON fs.class_type_id = fc.id 
                WHERE fc.flight_id = 2 AND fc.class_type = 'ECONOMY' AND fs.status = 'AVAILABLE'
                ORDER BY fs.id LIMIT 1""")
    ).scalar()
    
    connection.execute(
        text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                VALUES (5, :seat_id, 'Phạm Văn D', '001099067890', 'TKT-00006', 'ACTIVE')"""),
        {"seat_id": vn200_eco_seat2}
    )
    
    connection.execute(
        text("UPDATE FlightSeats SET status = 'BOOKED' WHERE id = :sid"),
        {"sid": vn200_eco_seat2}
    )
    
    connection.execute(
        text("UPDATE FlightClasses SET booked_seats = booked_seats + 1 WHERE flight_id = 2 AND class_type = 'ECONOMY'")
    )
    
    connection.execute(
        text("""INSERT INTO Payments (booking_id, transaction_date, transaction_id, amount, status)
                VALUES (5, :date, 'TXN-005-SUCCESS', 1500000, 'SUCCESS')"""),
        {"date": booking_date + timedelta(days=1, minutes=3)}
    )
    
    print("   📌 Booking 5: phamvand - 1 vé VN200 (CONFIRMED)")
    print("   ✅ Total: 5 bookings, 6 tickets")


def seed_notifications(connection):
    """
    Tạo thông báo mẫu:
    - Thông báo delay chuyến VN400 cho người có vé (giả sử nguyenvana từng đặt)
    - Thông báo chào mừng cho user mới
    """
    print("\n🔔 Seeding Notifications...")
    
    notifications = [
        {
            "user_id": 2,  # nguyenvana
            "title": "Chuyến bay VN400 bị delay",
            "message": "Chuyến bay VN400 (DAD→PQC) ngày mai đã bị hoãn 2 tiếng do thời tiết xấu. Giờ khởi hành mới: 14:00.",
            "is_read": False,
            "related_flight_id": 4
        },
        {
            "user_id": 3,  # tranthib  
            "title": "Nhắc nhở thanh toán",
            "message": "Đơn đặt vé BK004 của bạn đang chờ thanh toán. Vui lòng hoàn tất trong 24h để giữ chỗ.",
            "is_read": False,
            "related_flight_id": 3
        },
        {
            "user_id": 4,  # lethic
            "title": "Chào mừng đến với AirlineVN",
            "message": "Cảm ơn bạn đã đăng ký tài khoản. Hãy khám phá các chuyến bay và ưu đãi hấp dẫn!",
            "is_read": True,
            "related_flight_id": None
        },
    ]
    
    for notif in notifications:
        if notif["related_flight_id"]:
            connection.execute(
                text("""INSERT INTO Notifications (user_id, title, message, is_read, related_flight_id)
                        VALUES (:user_id, :title, :message, :is_read, :related_flight_id)"""),
                notif
            )
        else:
            connection.execute(
                text("""INSERT INTO Notifications (user_id, title, message, is_read)
                        VALUES (:user_id, :title, :message, :is_read)"""),
                notif
            )
    
    print(f"   ✅ Created {len(notifications)} notifications")


def seed_system_logs(connection):
    """
    Tạo log mẫu cho Admin xem (UC13)
    """
    print("\n📝 Seeding System Logs...")
    
    base_time = datetime.now() - timedelta(days=3)
    
    logs = [
        {
            "user_id": 1,  # admin
            "action_type": "FLIGHT_CREATE",
            "details": "Admin tạo chuyến bay VN100 (SGN→HAN)",
            "timestamp": base_time
        },
        {
            "user_id": 1,
            "action_type": "FLIGHT_CREATE", 
            "details": "Admin tạo chuyến bay VN200 (HAN→SGN)",
            "timestamp": base_time + timedelta(minutes=5)
        },
        {
            "user_id": 2,  # nguyenvana
            "action_type": "USER_LOGIN",
            "details": "User nguyenvana đăng nhập thành công",
            "timestamp": base_time + timedelta(hours=2)
        },
        {
            "user_id": 2,
            "action_type": "BOOKING_CREATE",
            "details": "User nguyenvana tạo booking BK001 - 2 vé VN100",
            "timestamp": base_time + timedelta(hours=2, minutes=10)
        },
        {
            "user_id": 2,
            "action_type": "PAYMENT_SUCCESS",
            "details": "Thanh toán thành công booking BK001, số tiền: 3,000,000 VND",
            "timestamp": base_time + timedelta(hours=2, minutes=15)
        },
        {
            "user_id": 2,
            "action_type": "BOOKING_CANCEL",
            "details": "User nguyenvana hủy booking BK003",
            "timestamp": base_time + timedelta(days=1)
        },
        {
            "user_id": 1,
            "action_type": "FLIGHT_UPDATE",
            "details": "Admin cập nhật trạng thái VN400 thành DELAYED",
            "timestamp": base_time + timedelta(days=2)
        },
        {
            "user_id": 3,  # tranthib
            "action_type": "USER_LOGIN",
            "details": "User tranthib đăng nhập thành công",
            "timestamp": datetime.now() - timedelta(hours=2)
        },
        {
            "user_id": 3,
            "action_type": "BOOKING_CREATE",
            "details": "User tranthib tạo booking BK004 - 1 vé VN300 (chờ thanh toán)",
            "timestamp": datetime.now() - timedelta(hours=1)
        },
    ]
    
    connection.execute(
        text("""INSERT INTO SystemLogs (user_id, action_type, details, timestamp)
                VALUES (:user_id, :action_type, :details, :timestamp)"""),
        logs
    )
    
    print(f"   ✅ Created {len(logs)} log entries")


def print_summary():
    """In tổng kết dữ liệu đã tạo"""
    print("\n" + "="*60)
    print("📊 SEED DATA SUMMARY")
    print("="*60)
    print("""
┌─────────────────────────────────────────────────────────────┐
│ USERS (Tất cả đều có password: 123456)                      │
├─────────────────────────────────────────────────────────────┤
│ admin      │ ADMIN │ Test quản trị (UC11-13)               │
│ nguyenvana │ USER  │ Có 2 booking OK, 1 cancelled          │
│ tranthib   │ USER  │ Có 1 booking PENDING (chờ thanh toán) │
│ lethic     │ USER  │ User mới, chưa có booking             │
│ phamvand   │ USER  │ Có 1 booking OK                       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ FLIGHTS (6 chuyến)                                          │
├─────────────────────────────────────────────────────────────┤
│ VN100 │ SGN→HAN │ SCHEDULED │ Economy: 1,500,000đ          │
│ VN200 │ HAN→SGN │ SCHEDULED │ Economy: 1,500,000đ          │
│ VN300 │ SGN→DAD │ SCHEDULED │ Economy: 900,000đ            │
│ VN400 │ DAD→PQC │ DELAYED   │ Test thông báo               │
│ VN500 │ HAN→DAD │ SCHEDULED │ Economy: 800,000đ            │
│ VN600 │ PQC→SGN │ CANCELLED │ Hiển thị chuyến đã hủy       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ BOOKINGS (5 booking)                                        │
├─────────────────────────────────────────────────────────────┤
│ BK001 │ nguyenvana │ CONFIRMED │ 2 vé VN100                 │
│ BK002 │ nguyenvana │ CONFIRMED │ 1 vé VN300 Business        │
│ BK003 │ nguyenvana │ CANCELLED │ Đã hủy, đã hoàn tiền       │
│ BK004 │ tranthib   │ PENDING   │ Chờ thanh toán (test UC07) │
│ BK005 │ phamvand   │ CONFIRMED │ 1 vé VN200                 │
└─────────────────────────────────────────────────────────────┘
    """)
    print("="*60)
    print("✅ Database seeded successfully!")
    print("="*60)


if __name__ == "__main__":
    print("\n🚀 Starting Database Seed Process...")
    print("="*60)
    
    with engine.connect() as connection:
        trans = connection.begin()
        try:
            create_tables(connection)
            seed_users(connection)
            seed_airports(connection)
            seed_aircrafts(connection)
            seed_flights(connection)
            seed_flight_classes_and_seats(connection)
            seed_bookings_and_tickets(connection)
            seed_notifications(connection)
            seed_system_logs(connection)
            
            trans.commit()
            print_summary()
            
        except Exception as e:
            trans.rollback()
            print(f"\n❌ Error: {e}")
            raise
