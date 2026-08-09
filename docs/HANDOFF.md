# Bàn giao cho phiên sau

**Từ:** phiên s07 · 2026-08-09 (Gemini 3.6 Flash)
**Cho:** phiên s08

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Triển khai 2 việc nhỏ nhưng quan trọng:
1. **Đưa `baton doctor` vào CI (GitHub Actions)**: Thêm bước chạy `python -m baton doctor` vào file `.github/workflows/ci.yml`. Vì `doctor` trả về exit code 0 khi chỉ có cảnh báo và chỉ lỗi thiếu tài liệu mới làm trả về 1, nên việc đưa vào CI sẽ kiểm tra tính nhất quán tài liệu của mọi PR mà không làm nổ CI bừa bãi.
2. **Thêm luật "Commit sớm từng mẩu" vào `CLAUDE.md`**: Bổ sung một nguyên tắc phòng ngừa cạn token vào phần "Luật bất di bất dịch" trong `CLAUDE.md`: "Cứ xong một mẩu chạy được thì commit ngay, đừng đợi đến cuối phiên".

## 2. Tiêu chí nghiệm thu

- `.github/workflows/ci.yml` chạy `python -m baton doctor` thành công.
- `CLAUDE.md` có thêm dòng quy tắc phòng ngự cạn token ("Commit sớm từng mẩu").
- `python -m pytest -q` xanh.
- Bổ sung thông tin model AI của phiên s08 vào `docs/MODELS.md`.

## 3. Bẫy đã gặp / lưu ý

- Máy Windows, đường dẫn có dấu cách. Luôn `pathlib`, `encoding="utf-8"`.
- Module đọc/ghi file thì không print (logic trả về dataclass).
- Lệnh `baton hook install` vừa làm ở s07 đã ghi vào `.claude/settings.json`.

## 4. Feedback của chủ dự án

- Chủ dự án không đọc code, chỉ chạy lệnh. Luôn cung cấp một lệnh cụ thể để họ tự chạy thử.
- Bắt buộc cập nhật bảng `docs/MODELS.md` khi đóng phiên.

## 5. Sau đó (s09+)

- Hook cho Antigravity / Gemini CLI.
- Đồng bộ GitHub Issues.

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt.
- Cửa gác trong `baton/end.py`.
