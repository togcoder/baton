# ADR-0001 — File là gốc, công cụ là phụ

- **Ngày:** 2026-08-09
- **Phiên:** s01
- **Trạng thái:** Đã chốt

## Bối cảnh

Baton giữ trí nhớ của một dự án được xây bởi nhiều model AI luân phiên. Câu hỏi đầu
tiên là lưu trí nhớ đó ở đâu: cơ sở dữ liệu SQLite, file JSON có cấu trúc, hay
Markdown thường?

Có một vấn đề vòng lặp: Baton là công cụ quản lý quy trình làm việc, nhưng chính nó
lại đang được xây bằng quy trình làm việc đó. Nếu Baton hỏng giữa chừng, quy trình
xây Baton cũng hỏng theo. Đây là rủi ro có thật, không phải giả định.

## Quyết định

**Toàn bộ dữ liệu Baton quản lý là file Markdown thường, con người đọc và sửa tay được.**

Baton chỉ là lớp tiện lợi và lớp cưỡng chế đặt lên trên. Nó không sở hữu dữ liệu.

Hệ quả bắt buộc:
- Không cơ sở dữ liệu, không định dạng nhị phân, không chỉ mục ẩn.
- Không có metadata nào mà thiếu nó thì file trở nên vô nghĩa.
- Mọi lệnh của Baton đều có thể thay thế bằng việc mở file ra sửa tay.

## Lý do

1. **Baton hỏng không làm kẹt dự án.** Đây là lý do quan trọng nhất. Công cụ lỗi thì
   cứ mở file ra sửa, không mất gì.
2. **Model AI đọc Markdown giỏi hơn mọi định dạng khác.** Không cần dạy chúng schema.
3. **Chủ dự án là người mới, không đọc code.** Nhưng họ đọc được tiếng Việt trong file
   Markdown, nên họ luôn kiểm soát được dự án của mình.
4. **Git diff có nghĩa.** Thay đổi trí nhớ dự án hiện ra trong lịch sử git dưới dạng
   đọc được, không phải một khối nhị phân đổi chỗ.

## Phương án đã loại

- **SQLite** — truy vấn tốt hơn, nhưng model không đọc trực tiếp được, chủ dự án
  không sửa tay được, và công cụ hỏng là mất quyền truy cập. Loại.
- **JSON/YAML có schema** — máy đọc tốt, người đọc kém, và schema sẽ trở thành thứ
  phải bảo trì. Loại.
- **Chỉ dùng git commit message** — quá ngắn, không chứa nổi lý do và bối cảnh. Loại.

## Hệ quả

- Baton chậm hơn khi dự án lớn (phải đọc file mỗi lần). Chấp nhận được: quy mô thực tế
  là vài chục file.
- Không truy vấn phức tạp được. Nếu sau này cần, dựng chỉ mục **dẫn xuất** — xoá đi
  vẫn dựng lại được từ file gốc. Không bao giờ để chỉ mục thành nguồn sự thật.
- Ràng buộc "tối đa 1 trang" cho STATE và HANDOFF trở nên thiết yếu, vì con người
  phải đọc được chúng.
