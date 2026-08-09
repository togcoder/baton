# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s05
**Giai đoạn:** M1 — Vòng đời phiên (hoàn thiện phát hiện bị cắt ngang)

## Đang ở đâu

Phiên s05 bổ sung tính năng tự động phát hiện phiên bị cắt ngang đột ngột (cạn token giữa chừng) trong `baton start`. Khi phát hiện 3 dấu hiệu (có file sửa dở chưa commit, HANDOFF chưa đổi, không có nhật ký mới), Baton sẽ cảnh báo thông tin commit cuối, danh sách file sửa dở và trạng thái test đỏ/xanh.

## Đã xong

- [x] M0: `status`, `start` — nền móng
- [x] M1: `end` (cửa gác), `init` (khuôn mẫu rỗng), `pause` (tạm dừng)
- [x] `baton start` phát hiện phiên trước bị cắt ngang đột ngột (3 dấu hiệu)
- [x] `adr new` — quản lý quyết định
- [x] `docs/MODELS.md` — bảng theo dõi model AI
- [x] 45 tests xanh

## Chưa xong (gần nhất trước)

- [ ] Hook `SessionStart` cho Claude Code
- [ ] Đồng bộ GitHub Issues
- [ ] `baton doctor` — kiểm tra tính nhất quán

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF dựa vào git status. Nếu commit giữa phiên thì báo sai.
- Danh tính git đặt ở mức repo (`togcoder`), chưa toàn cục.
