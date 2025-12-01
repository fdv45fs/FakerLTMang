# Kịch bản Kiểm thử & Demo (Scenarios)

Dưới đây là các kịch bản mẫu để bạn có thể phát triển thêm tính năng hoặc kiểm thử hệ thống.

## 1. Kịch bản: Chuyến bay bị Delay hoặc Hủy (Flight Delay/Cancellation)

**Mục tiêu:** Thông báo cho hành khách khi trạng thái chuyến bay thay đổi.

**Các bước thực hiện:**
1.  **Admin** cập nhật trạng thái `Flights.status` từ `SCHEDULED` sang `DELAYED` hoặc `CANCELLED`.
2.  Hệ thống tự động tìm tất cả các vé (`Tickets`) liên quan đến chuyến bay đó thông qua `FlightSeats` -> `FlightClasses` -> `Flights`.
3.  Từ danh sách vé, tìm ra danh sách người dùng (`Users`) đã đặt.
4.  Tạo bản ghi mới trong bảng `Notifications` cho từng người dùng:
    *   `title`: "Thông báo thay đổi lịch bay"
    *   `message`: "Chuyến bay VN123 của quý khách đã bị trễ/hủy..."
    *   `related_flight_id`: ID của chuyến bay.

**SQL gợi ý:**
```sql
-- 1. Cập nhật trạng thái
UPDATE Flights SET status = 'DELAYED', departure_time = departure_time + INTERVAL '2 hours' WHERE id = 10;

-- 2. Tìm người dùng bị ảnh hưởng (Pseudo-code logic)
-- SELECT DISTINCT b.user_id 
-- FROM Bookings b
-- JOIN Tickets t ON t.booking_id = b.id
-- JOIN FlightSeats fs ON t.flight_seat_id = fs.id
-- JOIN FlightClasses fc ON fs.class_type_id = fc.id
-- WHERE fc.flight_id = 10;
```

## 2. Kịch bản: Hoàn/Hủy Vé (Ticket Refund/Cancellation)

**Mục tiêu:** Người dùng hủy vé, ghế được nhả ra để người khác đặt.

**Các bước thực hiện:**
1.  **User** yêu cầu hủy vé (theo `ticket_number` hoặc `booking_id`).
2.  Kiểm tra điều kiện hủy (ví dụ: trước giờ bay 24h).
3.  Cập nhật `Tickets.status` = `CANCELLED`.
4.  Truy xuất `flight_seat_id` từ vé, cập nhật `FlightSeats.status` = `AVAILABLE` (để ghế trống trở lại).
5.  Cập nhật `Bookings.total_amount` (trừ tiền) hoặc cập nhật trạng thái `Bookings` nếu hủy hết vé.
6.  Ghi log vào `SystemLogs`.

**SQL gợi ý:**
```sql
-- Giả sử hủy vé có ID = 50
BEGIN;
    UPDATE Tickets SET status = 'CANCELLED' WHERE id = 50;
    
    -- Nhả ghế
    UPDATE FlightSeats 
    SET status = 'AVAILABLE' 
    WHERE id = (SELECT flight_seat_id FROM Tickets WHERE id = 50);
    
    -- Ghi log
    INSERT INTO SystemLogs (user_id, action_type, details, timestamp)
    VALUES (1, 'CANCEL_TICKET', 'User cancelled ticket 50', NOW());
COMMIT;
```

## 3. Kịch bản: Đặt vé & Giữ chỗ (Booking & Seat Locking)

**Mục tiêu:** Tránh việc 2 người cùng đặt 1 ghế (Race Condition).

**Các bước thực hiện:**
1.  **User A** chọn ghế 12A.
2.  Hệ thống kiểm tra `FlightSeats.status` của 12A.
3.  Nếu là `AVAILABLE`, cập nhật ngay thành `LOCKED` (Giữ chỗ trong 10 phút).
4.  User A tiến hành thanh toán.
5.  Nếu thanh toán thành công -> Cập nhật `LOCKED` thành `BOOKED`.
6.  Nếu quá 10 phút không thanh toán -> Cronjob quét và reset `LOCKED` về `AVAILABLE`.

## 4. Kịch bản: Check-in Online

**Mục tiêu:** Người dùng xác nhận lên máy bay.

**Các bước thực hiện:**
1.  User nhập mã vé.
2.  Hệ thống kiểm tra `Tickets.status` là `ACTIVE`.
3.  Hệ thống cập nhật trạng thái vé (có thể thêm cột `is_checked_in` vào bảng Tickets hoặc dùng bảng riêng).
4.  Gửi thẻ lên tàu bay (Boarding Pass) qua email/notification.
