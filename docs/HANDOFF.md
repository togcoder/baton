# Bàn giao cho phiên sau

**Từ:** phiên s03 · 2026-08-09
**Cho:** phiên s04

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Triển khai tính năng `baton pause` và sửa lại `baton start` để nhận biết trạng thái "bỏ dở" của phiên trước (do agent cạn token hoặc lỗi bất ngờ).
Chi tiết thiết kế đã được ghi lại ở `docs/BACKLOG.md`.

Yêu cầu chi tiết:
- Lệnh `baton pause` sẽ ghi trạng thái vào một file trung gian (ví dụ `.baton/paused`) thay vì hoàn tất qua git.
- Lệnh `baton start` khi mở đầu một phiên sẽ đọc file trạng thái. Nếu thấy `paused`, nó sẽ cảnh báo agent biết rằng phiên trước đang sửa dở mã nguồn.

## 2. Tiêu chí nghiệm thu

- Cú pháp lệnh `python -m baton pause` chạy mà không bị hỏng, thông báo người dùng rõ ràng.
- `python -m baton start` thông báo khi có trạng thái `paused`.
- Lệnh `baton end` phải dọn dẹp trạng thái `paused` nếu việc đóng phiên hoàn tất thành công.
- Có test tự động chứng minh luồng pause/start.

## 3. Bẫy đã gặp / lưu ý

- Cửa gác trong `baton end` rất nghiêm ngặt, hãy cẩn thận khi thay đổi logic.
- Vẫn dùng `pathlib` và bọc `encoding="utf-8"` cho các file.
- Tránh đặt code liên quan đến in ấn ra màn hình vào trong module nghiệp vụ, luôn trả về cấu trúc dữ liệu và xử lý output ở lớp `render.py`/`cli.py`.

## 4. Feedback của chủ dự án

*(Chưa có)*

## 5. Sau đó

Triển khai Hook `SessionStart` cho Claude Code và tích hợp với GitHub Issues.

## 6. KHÔNG được đụng vào

- Bộ file mẫu trong `baton/templates/`.
- Cửa gác của `baton end` đã rất kiên cố, tuyệt đối không được nới lỏng.
