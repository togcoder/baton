# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s04
**Giai đoạn:** M1 — Vòng đời phiên (xong)

## Đang ở đâu

Phiên s04 hoàn thành M1: lệnh `baton pause` đã hoạt động, `baton start` tự nhận ra phiên
trước bị tạm dừng và hiển thị cảnh báo chi tiết, `baton end` tự dọn dẹp trạng thái pause
khi đóng phiên thành công. Thêm file `docs/MODELS.md` để theo dõi model AI theo phiên.

Toàn bộ vòng đời phiên giờ đã đầy đủ: `init` → `start` → (làm việc) → `pause` hoặc `end`.

## Đã xong

- [x] M0: `status`, `start` — nền móng
- [x] M1: `end` (cửa gác), `init` (khuôn mẫu rỗng), `pause` (tạm dừng)
- [x] `adr new` — quản lý quyết định
- [x] `start` nhận ra pause và cảnh báo
- [x] `end` dọn dẹp pause khi đóng thành công
- [x] `docs/MODELS.md` — bảng theo dõi model AI
- [x] 41 tests xanh

## Chưa xong (gần nhất trước)

- [ ] `baton start` tự nhận ra phiên bị cắt ngang (không kịp pause) — 3 dấu hiệu
- [ ] Hook `SessionStart` cho Claude Code
- [ ] Đồng bộ GitHub Issues
- [ ] `baton doctor` — kiểm tra tính nhất quán

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF dựa vào git status. Nếu commit giữa phiên thì báo sai.
- `baton start` chưa phát hiện phiên bị cắt ngang đột ngột (chỉ phát hiện pause chủ động).
- Danh tính git đặt ở mức repo (`togcoder`), chưa toàn cục.
