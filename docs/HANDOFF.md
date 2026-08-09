# Bàn giao cho phiên sau

**Từ:** phiên s09 · 2026-08-09 (Gemini 3.6 Flash)
**Cho:** phiên s10

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Phiên s09 đã hoàn thành tính năng đồng bộ và hiển thị GitHub Issues (`baton issue sync` & `baton issue list`).
Ở phiên s10, bạn cần triển khai 1 trong các nhiệm vụ kế tiếp:
1. **Hook tự động nạp bối cảnh cho Antigravity / Gemini CLI**: Mở rộng hệ thống hook tự động chạy `baton start` khi người dùng mở phiên làm việc mới trên Antigravity / Gemini CLI.
2. **Đóng gói file `.exe`**: Nghiên cứu và đóng gói Baton thành file nhị phân độc lập chạy được trên Windows không cần Python môi trường. (Nhớ tạo ADR mới nếu cần dùng thư viện ngoài như PyInstaller/Nuitka).

## 2. Tiêu chí nghiệm thu

- 71 tests hiện tại tiếp tục giữ màu xanh (`python -m pytest -q`).
- Bổ sung unit test đầy đủ cho tính năng mới.
- Cập nhật thông tin phiên s10 vào `docs/MODELS.md`.

## 3. Bẫy đã gặp / lưu ý

- Windows đường dẫn dùng `pathlib`, `encoding="utf-8"`.
- Đảm bảo tuân thủ "Commit sớm từng mẩu" trong `CLAUDE.md`.
- `baton issue sync` ghi ra file `docs/ISSUES.md`, đây không phải tài liệu bắt buộc nhưng nằm trong luồng dữ liệu của M4.

## 4. Feedback của chủ dự án

- Chủ dự án không đọc code, chỉ chạy lệnh. Luôn cung cấp một lệnh cụ thể để họ tự chạy thử.
- Bắt buộc cập nhật bảng `docs/MODELS.md` khi đóng phiên.

## 5. Sau đó (s11+)

- Thống kê phiên làm việc (M5).

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt.
- Cửa gác trong `baton/end.py`.
