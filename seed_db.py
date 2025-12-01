import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from faker import Faker

# 1. Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")

# 2. Setup Database Connection
engine = create_engine(DATABASE_URL)
fake = Faker()

def create_tables(connection):
    print("Creating tables...")
    
    # Drop tables in reverse order of dependencies to avoid foreign key constraint errors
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

    # Create tables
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
    print("Tables created successfully.")

def seed_data(connection):
    print("Seeding data...")
    
    # 1. Users
    users = []
    for _ in range(20):
        user = {
            "username": fake.user_name(),
            "password_hash": fake.sha256(),
            "full_name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "role": random.choice(['USER', 'ADMIN', 'STAFF'])
        }
        users.append(user)
    
    connection.execute(
        text("INSERT INTO Users (username, password_hash, full_name, email, phone, role) VALUES (:username, :password_hash, :full_name, :email, :phone, :role)"),
        users
    )
    
    # Get User IDs
    user_ids = [row[0] for row in connection.execute(text("SELECT id FROM Users")).fetchall()]

    # 2. Airports
    airports = [
        {"code": "SGN", "name": "Tan Son Nhat International Airport", "city": "Ho Chi Minh City"},
        {"code": "HAN", "name": "Noi Bai International Airport", "city": "Hanoi"},
        {"code": "DAD", "name": "Da Nang International Airport", "city": "Da Nang"},
        {"code": "PQC", "name": "Phu Quoc International Airport", "city": "Phu Quoc"},
        {"code": "VDO", "name": "Van Don International Airport", "city": "Quang Ninh"},
    ]
    connection.execute(
        text("INSERT INTO Airports (code, name, city) VALUES (:code, :name, :city)"),
        airports
    )
    airport_ids = [row[0] for row in connection.execute(text("SELECT id FROM Airports")).fetchall()]

    # 3. Aircrafts
    aircrafts = [
        {"model": "Boeing 787", "total_capacity": 300},
        {"model": "Airbus A350", "total_capacity": 350},
        {"model": "Airbus A321", "total_capacity": 200},
    ]
    connection.execute(
        text("INSERT INTO Aircrafts (model, total_capacity) VALUES (:model, :total_capacity)"),
        aircrafts
    )
    aircraft_ids = [row[0] for row in connection.execute(text("SELECT id FROM Aircrafts")).fetchall()]

    # 4. Flights
    flights = []
    for _ in range(10):
        origin = random.choice(airport_ids)
        dest = random.choice([aid for aid in airport_ids if aid != origin])
        dept_time = fake.date_time_between(start_date="now", end_date="+30d")
        duration = timedelta(hours=random.randint(1, 5))
        
        flights.append({
            "flight_code": f"VN{random.randint(100, 999)}",
            "aircraft_id": random.choice(aircraft_ids),
            "origin_airport_id": origin,
            "destination_airport_id": dest,
            "departure_time": dept_time,
            "arrival_time": dept_time + duration,
            "status": "SCHEDULED"
        })
    
    connection.execute(
        text("""INSERT INTO Flights (flight_code, aircraft_id, origin_airport_id, destination_airport_id, departure_time, arrival_time, status) 
                VALUES (:flight_code, :aircraft_id, :origin_airport_id, :destination_airport_id, :departure_time, :arrival_time, :status)"""),
        flights
    )
    flight_ids = [row[0] for row in connection.execute(text("SELECT id FROM Flights")).fetchall()]

    # 5. FlightClasses & FlightSeats
    # For each flight, create classes and seats
    for flight_id in flight_ids:
        # Economy
        connection.execute(
            text("""INSERT INTO FlightClasses (flight_id, class_type, price, total_seats, booked_seats, info) 
                    VALUES (:flight_id, 'ECONOMY', :price, :total_seats, 0, 'Standard seat')"""),
            {"flight_id": flight_id, "price": random.uniform(50, 200), "total_seats": 100}
        )
        # Get the class ID we just inserted
        eco_class_id = connection.execute(text("SELECT id FROM FlightClasses WHERE flight_id = :fid AND class_type = 'ECONOMY' ORDER BY id DESC LIMIT 1"), {"fid": flight_id}).scalar()
        
        # Business
        connection.execute(
            text("""INSERT INTO FlightClasses (flight_id, class_type, price, total_seats, booked_seats, info) 
                    VALUES (:flight_id, 'BUSINESS', :price, :total_seats, 0, 'Luxury seat')"""),
            {"flight_id": flight_id, "price": random.uniform(300, 800), "total_seats": 20}
        )
        biz_class_id = connection.execute(text("SELECT id FROM FlightClasses WHERE flight_id = :fid AND class_type = 'BUSINESS' ORDER BY id DESC LIMIT 1"), {"fid": flight_id}).scalar()

        # Generate Seats for Economy
        eco_seats = []
        for r in range(1, 21): # 20 rows
            for c in ['A', 'B', 'C', 'D', 'E', 'F']:
                eco_seats.append({
                    "seat_number": f"{r}{c}",
                    "class_type_id": eco_class_id,
                    "status": "AVAILABLE"
                })
        # Limit to 100 seats roughly or just insert all generated
        connection.execute(
            text("INSERT INTO FlightSeats (seat_number, class_type_id, status) VALUES (:seat_number, :class_type_id, :status)"),
            eco_seats[:100]
        )

        # Generate Seats for Business
        biz_seats = []
        for r in range(1, 6): # 5 rows
            for c in ['A', 'C', 'D', 'F']:
                biz_seats.append({
                    "seat_number": f"{r}{c}",
                    "class_type_id": biz_class_id,
                    "status": "AVAILABLE"
                })
        connection.execute(
            text("INSERT INTO FlightSeats (seat_number, class_type_id, status) VALUES (:seat_number, :class_type_id, :status)"),
            biz_seats[:20]
        )

    # 6. Bookings & Tickets
    # Create some bookings
    print("Creating bookings...")
    for _ in range(100):
        uid = random.choice(user_ids)
        booking_ref = fake.bothify(text='??####')
        
        # Create Booking
        connection.execute(
            text("""INSERT INTO Bookings (user_id, booking_date, total_amount, status, booking_reference) 
                    VALUES (:user_id, NOW(), 0, 'CONFIRMED', :ref)"""),
            {"user_id": uid, "ref": booking_ref}
        )
        booking_id = connection.execute(text("SELECT id FROM Bookings WHERE booking_reference = :ref"), {"ref": booking_ref}).scalar()
        
        # Pick a random flight and seat
        # Find an available seat RANDOMLY to distribute bookings across flights
        available_seat = connection.execute(text("""
            SELECT fs.id, fc.price 
            FROM FlightSeats fs 
            JOIN FlightClasses fc ON fs.class_type_id = fc.id
            WHERE fs.status = 'AVAILABLE' 
            ORDER BY RANDOM()
            LIMIT 1
        """)).fetchone()
        
        if available_seat:
            seat_id, price = available_seat
            
            # Create Ticket
            connection.execute(
                text("""INSERT INTO Tickets (booking_id, flight_seat_id, passenger_name, passenger_ic_number, ticket_number, status)
                        VALUES (:bid, :sid, :name, :ic, :tno, 'ACTIVE')"""),
                {
                    "bid": booking_id,
                    "sid": seat_id,
                    "name": fake.name(),
                    "ic": fake.ssn(),
                    "tno": fake.bothify(text='TKT-#####')
                }
            )
            
            # Update Seat Status
            connection.execute(
                text("UPDATE FlightSeats SET status = 'BOOKED' WHERE id = :id"),
                {"id": seat_id}
            )
            
            # Update Booking Amount
            connection.execute(
                text("UPDATE Bookings SET total_amount = :amt WHERE id = :id"),
                {"amt": price, "id": booking_id}
            )
            
            # Create Payment
            connection.execute(
                text("""INSERT INTO Payments (booking_id, transaction_date, transaction_id, amount, status)
                        VALUES (:bid, NOW(), :tid, :amt, 'SUCCESS')"""),
                {
                    "bid": booking_id,
                    "tid": fake.uuid4(),
                    "amt": price
                }
            )

    print("Data seeded successfully.")

if __name__ == "__main__":
    with engine.connect() as connection:
        trans = connection.begin()
        try:
            create_tables(connection)
            seed_data(connection)
            trans.commit()
        except Exception as e:
            trans.rollback()
            print(f"Error: {e}")
            raise
