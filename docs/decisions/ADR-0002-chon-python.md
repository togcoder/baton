# ADR-0002 — Dùng Python, không phụ thuộc ngoài

- **Ngày:** 2026-08-09
- **Phiên:** s01
- **Trạng thái:** Đã chốt

## Bối cảnh

Máy chủ dự án (Windows 11) có sẵn: Python 3.13, Node 22, .NET, Java. Không có Rust,
Go, Godot. Chủ dự án tự nhận là người mới, không đọc code, và sẽ đóng vai chủ sản phẩm
kiêm người kiểm thử cuối. Code sẽ do nhiều model AI khác nhau viết luân phiên.

## Quyết định

**Python 3.11+, chỉ dùng thư viện chuẩn.** Không thêm phụ thuộc ngoài nếu chưa có ADR
riêng cho phụ thuộc đó.

Test chạy bằng `pytest` với `pythonpath = ["src"]`, nghĩa là **không cần `pip install`**
để chạy test.

## Lý do

1. **Dễ đọc nhất.** Khi chủ dự án tò mò mở file ra xem, Python là thứ họ có cơ hội
   hiểu được. Đây là yếu tố quyết định.
2. **Mọi model viết Python tốt nhất.** Nhiều dữ liệu huấn luyện nhất → ít lỗi vặt khi
   luân phiên nhiều model khác nhau. Quan trọng vì đây là dự án đa-model.
3. **Không phải dựng toolchain.** Python đã có sẵn trên máy.
4. **Output của pytest người thường đọc được** — xanh/đỏ kèm câu mô tả rõ ràng. Với một
   chủ dự án không đọc code, đây là cổng chất lượng duy nhất họ hiểu được.
5. **Baton chỉ đọc/ghi file Markdown.** Không cần hiệu năng, không cần kiểu tĩnh mạnh.
   Python thừa sức.

Về việc cấm phụ thuộc ngoài: mỗi thư viện là một thứ có thể hỏng mà chủ dự án không
tự sửa được, và một bước cài đặt có thể thất bại. Với công cụ chỉ đọc file, thư viện
chuẩn là đủ. `argparse`, `pathlib`, `subprocess` lo hết.

## Phương án đã loại

- **TypeScript/Node** — kiểu tĩnh giúp nhiều model không phá vỡ giao diện của nhau,
  đó là ưu điểm thật. Nhưng khó đọc hơn với người mới, và hệ sinh thái sẽ kéo dự án về
  phía web — thứ chủ dự án nói rõ là đã chán. Loại.
- **C#/.NET** — kiểu mạnh nhất, mở đường lên ứng dụng desktop. Nhưng nặng nề cho một
  công cụ dòng lệnh đọc file, và người mới khó đọc. Loại.
- **Rust** — chưa cài, phải dựng toolchain, và người mới gần như không đọc nổi. Loại.

## Hệ quả

- Đóng gói thành `.exe` sẽ phiền hơn. Chấp nhận, để lại `docs/BACKLOG.md`.
- Không có kiểu tĩnh → phải bù bằng test kỹ và ranh giới module rõ ràng
  (xem `docs/ARCHITECTURE.md`).
- Nếu sau này thật sự cần một thư viện ngoài, viết ADR mới thay thế ADR này.
