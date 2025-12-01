import os
import random
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("Error: DATABASE_URL not found in .env")
    exit(1)

engine = create_engine(DATABASE_URL)

def list_flights():
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id, flight_code, status, departure_time FROM Flights ORDER BY id DESC LIMIT 10"))
        print("\n--- 10 Chuyến bay gần nhất ---")
        print(f"{'ID':<5} {'Code':<10} {'Status':<15} {'Departure Time'}")
        print("-" * 50)
        for row in result:
            print(f"{row[0]:<5} {row[1]:<10} {row[2]:<15} {row[3]}")

def delay_flight():
    list_flights()
    try:
        flight_id = input("\nNhập ID chuyến bay muốn Delay: ")
        hours = input("Nhập số giờ Delay (ví dụ: 2): ")
        
        with engine.connect() as conn:
            trans = conn.begin()
            try:
                # 1. Cập nhật trạng thái chuyến bay
                conn.execute(
                    text(f"UPDATE Flights SET status = 'DELAYED', departure_time = departure_time + INTERVAL '{hours} hours' WHERE id = :id"), 
                    {"id": flight_id}
                )
                
                # 2. Tìm hành khách bị ảnh hưởng để gửi thông báo
                # Logic: Tickets -> FlightSeats -> FlightClasses -> Flights
                sql_get_users = """
                    SELECT DISTINCT b.user_id 
                    FROM Bookings b
                    JOIN Tickets t ON t.booking_id = b.id
                    JOIN FlightSeats fs ON t.flight_seat_id = fs.id
                    JOIN FlightClasses fc ON fs.class_type_id = fc.id
                    WHERE fc.flight_id = :fid AND t.status = 'ACTIVE'
                """
                users = conn.execute(text(sql_get_users), {"fid": flight_id}).fetchall()
                
                count = 0
                for user in users:
                    user_id = user[0]
                    conn.execute(text("""
                        INSERT INTO Notifications (user_id, title, message, related_flight_id)
                        VALUES (:uid, 'Thông báo trễ chuyến', 'Chuyến bay của bạn đã bị lùi lịch.', :fid)
                    """), {"uid": user_id, "fid": flight_id})
                    count += 1
                    
                trans.commit()
                print(f"\n[SUCCESS] Đã cập nhật chuyến bay {flight_id}. Đã gửi thông báo cho {count} hành khách.")
            except Exception as e:
                trans.rollback()
                print(f"\n[ERROR] Lỗi: {e}")
    except Exception as e:
        print(f"Input error: {e}")

def cancel_ticket():
    print("\n--- Hủy vé & Nhả ghế ---")
    ticket_num = input("Nhập mã vé (Ticket Number) để hủy (Enter để chọn ngẫu nhiên 1 vé Active): ")
    
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            # Nếu không nhập, lấy ngẫu nhiên 1 vé đang ACTIVE
            if not ticket_num:
                res = conn.execute(text("SELECT ticket_number FROM Tickets WHERE status = 'ACTIVE' LIMIT 1")).fetchone()
                if res:
                    ticket_num = res[0]
                    print(f"-> Đã chọn vé ngẫu nhiên: {ticket_num}")
                else:
                    print("[INFO] Không tìm thấy vé nào đang ACTIVE.")
                    return

            # Lấy thông tin vé
            t_info = conn.execute(text("SELECT id, flight_seat_id FROM Tickets WHERE ticket_number = :tn"), {"tn": ticket_num}).fetchone()
            if not t_info:
                print("[ERROR] Không tìm thấy vé.")
                return
            
            t_id, seat_id = t_info
            
            # 1. Cập nhật trạng thái vé
            conn.execute(text("UPDATE Tickets SET status = 'CANCELLED' WHERE id = :id"), {"id": t_id})
            
            # 2. Nhả ghế (Cập nhật FlightSeats)
            conn.execute(text("UPDATE FlightSeats SET status = 'AVAILABLE' WHERE id = :id"), {"id": seat_id})
            
            # 3. Ghi Log
            conn.execute(text("""
                INSERT INTO SystemLogs (action_type, details, timestamp)
                VALUES ('CANCEL_TICKET', :details, NOW())
            """), {"details": f"Cancelled ticket {ticket_num}, released seat {seat_id}"})
            
            trans.commit()
            print(f"[SUCCESS] Vé {ticket_num} đã hủy. Ghế {seat_id} đã chuyển về trạng thái AVAILABLE.")
        except Exception as e:
            trans.rollback()
            print(f"[ERROR] Lỗi: {e}")

def main():
    while True:
        print("\n" + "="*30)
        print("   SIMULATION CONTROL PANEL")
        print("="*30)
        print("1. Delay Chuyến bay (Gửi thông báo)")
        print("2. Hủy Vé (Nhả ghế)")
        print("3. Thoát")
        
        choice = input("Chọn chức năng (1-3): ")
        
        if choice == '1':
            delay_flight()
        elif choice == '2':
            cancel_ticket()
        elif choice == '3':
            print("Goodbye!")
            break
        else:
            print("Lựa chọn không hợp lệ.")

if __name__ == "__main__":
    main()
