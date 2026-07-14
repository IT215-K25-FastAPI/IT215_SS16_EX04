## PHẦN 1: PHÂN TÍCH VÀ ĐỀ XUẤT ĐA GIẢI PHÁP

### 6.1. Phân tích đầu vào và đầu ra

- **Dữ liệu kiểm tra đầu tiên:** Kiểm tra sự tồn tại của `course_id` trong bảng `Course`. Nếu không tồn tại, trả về lỗi 404.
- **Điều kiện lọc Enrollment:** `course_id` khớp với đầu vào, trạng thái (`status`) phải là `STUDYING` hoặc `COMPLETED`.
- **Điều kiện lọc Student:** Trạng thái (`status`) của sinh viên phải là `ACTIVE`.
- **Loại bỏ sinh viên trùng:** Sử dụng `DISTINCT` trong truy vấn SQL hoặc xử lý bằng `Set` (nếu dùng code logic).
- **Trả về danh sách rỗng:** Khi khóa học tồn tại (đã vượt qua bước kiểm tra 404) nhưng không có bản ghi nào trong `Enrollment` thỏa mãn điều kiện lọc.

### 6.2. Đề xuất hai giải pháp

- **Giải pháp 1 (Truy vấn từng phần):** Lấy danh sách `Enrollment` từ database trước, sau đó dùng vòng lặp trong Python để truy vấn thông tin từng `Student` và lọc dữ liệu.
- **Giải pháp 2 (Sử dụng JOIN):** Thực hiện một truy vấn SQL duy nhất kết hợp `JOIN` bảng `Student` và `Enrollment` với các điều kiện lọc được áp dụng ngay tại tầng Database.

---

## PHẦN 2: SO SÁNH VÀ LỰA CHỌN

### 6.3. Lập bảng so sánh

| Tiêu chí             | Giải pháp dùng vòng lặp       | Giải pháp dùng JOIN                |
| :------------------- | :---------------------------- | :--------------------------------- |
| **Độ dễ hiểu**       | Cao (Logic tuần tự, dễ debug) | Trung bình (Cần hiểu SQL phức tạp) |
| **Số câu truy vấn**  | Nhiều ($N+1$ vấn đề)          | Chỉ 1 câu truy vấn                 |
| **Tốc độ (nhỏ)**     | Tương đương                   | Nhanh hơn một chút                 |
| **Tốc độ (lớn)**     | Rất chậm                      | Rất nhanh                          |
| **Bộ nhớ sử dụng**   | Tốn kém (nạp nhiều object)    | Tối ưu (chỉ lấy data cần thiết)    |
| **Khả năng bảo trì** | Khó (nếu logic phức tạp)      | Tốt (Logic tập trung tại DB)       |
| **Khả năng mở rộng** | Kém                           | Tốt                                |

- **Giải pháp dễ hiểu hơn:** Giải pháp dùng vòng lặp phù hợp với người mới vì tư duy tách biệt giữa "lấy danh sách" và "xử lý dữ liệu".
- **Giải pháp tạo nhiều truy vấn:** Giải pháp dùng vòng lặp gây ra vấn đề $N+1$ (1 truy vấn lấy danh sách, $N$ truy vấn lấy thông tin sinh viên).
- **Khi có 1.000 sinh viên:** Giải pháp `JOIN` vượt trội hoàn toàn vì Database tối ưu hóa việc quét dữ liệu tốt hơn code Python.
- **Thêm điều kiện:** `JOIN` linh hoạt hơn khi cần thêm các filter phức tạp từ các bảng liên quan.
- **Nguy cơ chậm API:** Giải pháp vòng lặp có nguy cơ gây chậm nghiêm trọng do Overhead của việc kết nối database lặp đi lặp lại.

### 6.4. Lựa chọn giải pháp

- **Giải pháp được chọn:** Giải pháp 2 (Sử dụng `JOIN`).
- **Lý do:** Tối ưu hóa hiệu năng, giảm tải cho server ứng dụng, tránh vấn đề $N+1$, đảm bảo tính nhất quán của dữ liệu tại tầng DB.
- **Bối cảnh giải pháp vòng lặp phù hợp:** Khi dữ liệu nằm ở hai microservices khác nhau (không thể `JOIN` trực tiếp bằng SQL), bắt buộc phải gọi API hoặc query riêng biệt rồi xử lý bằng code.
- **Sự đánh đổi:** Phải viết truy vấn SQL phức tạp hơn và hiểu rõ cách thức hoạt động của các loại `JOIN` (INNER JOIN).

---

## PHẦN 3: THIẾT KẾ VÀ TRIỂN KHAI

### 6.5. Thiết kế các bước thực hiện

1.  **Nhận yêu cầu:** Lấy `course_id` từ path parameter.
2.  **Kiểm tra tồn tại:** Truy vấn DB xem khóa học có tồn tại không. Nếu không -> 404.
3.  **Truy vấn chính:** Thực hiện `JOIN` giữa `Course`, `Enrollment`, `Student` với các điều kiện:
    - `Enrollment.course_id == course_id`
    - `Enrollment.status` in (`STUDYING`, `COMPLETED`)
    - `Student.status == 'ACTIVE'`
4.  **Sắp xếp:** `ORDER BY Student.full_name ASC`.
5.  **Format:** Chuyển đổi dữ liệu sang định dạng JSON theo cấu trúc yêu cầu.
