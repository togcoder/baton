# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s03
**Giai đoạn:** M1 — Vòng đời phiên (gần xong)

## Đang ở đâu

Phiên s03 đã sửa thành công lệnh `baton init`. Hiện tại, bộ file mẫu trong `baton/templates` đã được chuyển sang định dạng "khuôn rỗng có chỗ điền", đảm bảo khi chạy `init` ở dự án mới, người dùng không bị dính nội dung của chính Baton nữa. Các module `init.py` và `adr.py` đã được refactor để đảm bảo tuân thủ kiến trúc: tách biệt logic và CLI/in ấn (sử dụng dataclasses và `render.py`).

## Đã xong

- [x] Sửa `baton init` để sinh ra tài liệu khuôn mẫu rỗng, không chứa chữ "Baton".
- [x] Refactor `init.py` và `adr.py` để không in ra màn hình.
- [x] Giữ CI xanh với 36 tests tự động.

## Chưa xong (gần nhất trước)

- [ ] `baton pause` — nghi thức bỏ dở khi agent cạn token giữa chừng.
- [ ] `baton start` tự nhận ra phiên trước bị cắt ngang.
- [ ] Hook `SessionStart` cho Claude Code.
- [ ] Đồng bộ GitHub Issues.

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF dựa vào "file có thay đổi chưa commit" bằng `git status`. Do đó nếu commit giữa phiên thì nó báo sai.
- Danh tính git đặt ở mức repo (`togcoder`), chưa đặt toàn cục.
