# Bàn giao cho phiên sau

**Từ:** phiên s05 · 2026-08-09 (Gemini 3.6 Flash)
**Cho:** phiên s06

> Phiên sau **viết đè** toàn bộ file này khi kết thúc. Giữ nguyên các đề mục.

---

## 1. Nhiệm vụ tiếp theo

Triển khai **`baton doctor`** — công cụ kiểm tra tính nhất quán của không gian làm việc Baton.

Chi tiết thiết kế (từ `docs/BACKLOG.md`):
`baton doctor` kiểm tra:
1. `docs/STATE.md` có quá dài không (cảnh báo nếu > 100 dòng hoặc > 1 trang).
2. `docs/HANDOFF.md` có chưa được cập nhật so với phiên gần nhất không.
3. `docs/journal/` có bị nhảy số hiệu phiên không (ví dụ s01 -> s03 thiếu s02).
4. Các tài liệu bắt buộc có đủ không.

## 2. Tiêu chí nghiệm thu

- Lệnh `python -m baton doctor` chạy và in ra báo cáo dạng kiểm tra `[✓] / [!] / [✗]`.
- Có test tự động cho `baton doctor` trong `tests/test_doctor.py`.
- `python -m pytest -q` xanh.
- Cập nhật `docs/MODELS.md` với thông tin model AI của phiên s06.

## 3. Bẫy đã gặp / lưu ý

- Máy Windows, đường dẫn có dấu cách. Luôn dùng `pathlib`, `encoding="utf-8"`.
- Module đọc file thì không in màn hình (`doctor.py` trả về dataclass, `render.py` định dạng, `cli.py` in).
- Cửa gác `baton end` không được nới lỏng.

## 4. Feedback của chủ dự án

- Cần ghi nhận thông tin model AI chính xác vào `docs/MODELS.md` khi đóng phiên để chủ dự án tiện đánh giá.

## 5. Sau đó (s07+)

- Hook `SessionStart` cho Claude Code / Antigravity CLI.
- Đồng bộ GitHub Issues.

## 6. KHÔNG được đụng vào

- `docs/CHARTER.md` — hiến pháp.
- `docs/decisions/ADR-0001`, `ADR-0002` — đã chốt.
- Cửa gác trong `baton/end.py`.
