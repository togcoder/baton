# Bàn giao cho phiên sau

**Từ:** phiên s08 · 2026-08-09 (Gemini Antigravity)
**Cho:** phiên s09

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Phiên s08 đã hoàn thành việc đưa `doctor` vào CI và thêm luật "commit sớm" vào `CLAUDE.md`.
Tiếp theo ở phiên s09, bạn cần triển khai một trong các tính năng quan trọng sau:
1. **Hook tự động nạp bối cảnh cho Antigravity / Gemini CLI**: Tương tự như đã làm cho Claude Code ở s07, hãy thiết lập để người dùng hệ thống này cũng tự động gọi `baton start` khi phiên bắt đầu. (Lưu ý: tham khảo tài liệu skill của Antigravity để viết).
2. **Đồng bộ GitHub Issues**: Lấy issue từ GitHub để hiển thị vào trong terminal / sổ sách.
3. **Đóng gói `.exe`**: Dùng công cụ đóng gói để người dùng có thể chạy `baton` không cần cài Python.

Hãy thảo luận với chủ dự án (người dùng) để chọn 1 trong 3 nhiệm vụ trên trước khi bắt tay làm. Nếu tự động, hãy làm hook Antigravity.

## 2. Tiêu chí nghiệm thu

- Mã nguồn hoạt động tốt, 100% tests hiện tại vẫn pass.
- Các bài test mới phải được viết cho bất kỳ đoạn logic mới nào được thêm vào.
- Nếu thêm thư viện ngoài, phải tạo ADR trước (nhắc lại: ADR-0002 quy định không thư viện ngoài, cần có ngoại lệ nếu đóng gói hoặc gọi API).

## 3. Bẫy đã gặp / lưu ý

- Máy Windows, đường dẫn có dấu cách. Luôn `pathlib`, `encoding="utf-8"`.
- Nếu dùng PowerShell để commit, chú ý các ký tự đặc biệt hoặc command chain. Khuyến nghị chạy từng lệnh riêng lẻ.
- Cứ xong một mẩu chạy được thì phải commit ngay (luật trong CLAUDE.md).

## 4. Feedback của chủ dự án

- Chủ dự án không đọc code, chỉ chạy lệnh. Luôn cung cấp một lệnh cụ thể để họ tự chạy thử.
- Bắt buộc cập nhật bảng `docs/MODELS.md` khi đóng phiên.

## 5. Sau đó (s10+)

- (Phụ thuộc vào nhiệm vụ s09 đã chọn) - Hoàn thiện các tính năng còn lại trong backlog.

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt.
- Cửa gác trong `baton/end.py`.
