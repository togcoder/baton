# Bàn giao cho phiên sau

**Từ:** phiên s01 · 2026-08-09
**Cho:** phiên s02

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Làm lệnh **`baton end`** — nghi thức đóng phiên.

Hiện tại nghi thức đóng phiên đang phải làm thủ công và phụ thuộc vào việc model
có nhớ hay không. Đây chính là điểm yếu lớn nhất của toàn hệ thống. `baton end`
phải biến nó thành một lệnh.

Lệnh này cần:

1. Chạy `pytest`, **từ chối tiếp tục nếu test đỏ** và in rõ lý do bằng tiếng Việt.
2. Tự suy ra số hiệu phiên tiếp theo từ các file trong `docs/journal/`.
3. Tạo file nhật ký `docs/journal/<YYYY-MM-DD>-s<NN>.md` từ khuôn mẫu.
4. Kiểm tra `docs/STATE.md` đã được sửa trong phiên này chưa (so với git). Chưa thì chặn.
5. Kiểm tra `docs/HANDOFF.md` đã được viết đè chưa. Chưa thì chặn.
6. In ra danh sách việc còn thiếu, dạng danh sách kiểm tra tiếng Việt.

## 2. Tiêu chí nghiệm thu

Chủ dự án gõ `python -m baton end` và:

- Nếu mọi thứ đủ → in bản tóm tắt phiên và câu lệnh commit gợi ý.
- Nếu thiếu → in đúng chỗ thiếu, bằng tiếng Việt dễ hiểu, kèm cách khắc phục.
- Có test tự động cho **cả hai trường hợp** (đủ và thiếu), dùng thư mục tạm.
- `python -m pytest -q` xanh.

## 3. Bẫy đã gặp / lưu ý

- Máy chủ dự án là **Windows**, shell là PowerShell. Đường dẫn dự án **có dấu cách** —
  luôn bọc trong dấu nháy kép. Dùng `pathlib`, đừng nối chuỗi đường dẫn.
- File có tiếng Việt → luôn đọc/ghi với `encoding="utf-8"`. Mặc định của Windows
  không phải UTF-8 và sẽ làm hỏng dấu.
- Gói `baton/` nằm **ngay thư mục gốc**, không dùng layout `src/`. Nhờ vậy cả
  `python -m baton` lẫn `python -m pytest` đều chạy mà **không cần `pip install`**.
  Đừng chuyển sang `src/` — phiên s01 đã thử và phải quay lại vì lệnh không chạy nổi.
- `pytest` phải cài sẵn trên máy (`python -m pip install pytest`). Đây là công cụ test,
  không tính là phụ thuộc của sản phẩm.
- Chưa có thư viện ngoài nào. Muốn thêm phải viết ADR trước (xem `CLAUDE.md`).
- **Máy chưa đặt danh tính git** (`user.name` / `user.email` toàn cục đều trống).
  Phiên s01 phải commit bằng `git -c user.name=... -c user.email=... commit`.
  Nếu chủ dự án chưa tự đặt, cứ dùng lại cách đó thay vì báo lỗi rồi dừng.

## 4. Feedback của chủ dự án

*(Chưa có — đây là phiên đầu tiên. Chủ dự án ghi trực tiếp vào mục này bất cứ lúc nào,
phiên sau bắt buộc phải đọc.)*

## 5. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp, chỉ đổi khi có ADR.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt. Muốn khác thì viết ADR mới.
- Đừng thêm giao diện web, server, hay bất kỳ tính năng nào gọi API model.
  Xem mục "Baton KHÔNG làm gì" trong hiến pháp.
