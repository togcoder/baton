# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s02
**Giai đoạn:** M1 — Vòng đời phiên (gần xong)

## Đang ở đâu

Bốn lệnh đã chạy: `status`, `start`, `end`, `init`, cộng `adr new`. Repo đã lên GitHub
(`togcoder/baton`, public) và CI chạy thật, xanh.

Phiên s02 do hai agent làm nối nhau: **antigravity** viết `end`/`init`/`adr new` và dựng
repo GitHub, sau đó **Claude Opus 5** sửa lại cửa gác của `end` và dọn sổ sách.

Cửa gác đóng phiên giờ đã đáng tin: nó chặn khi test đỏ, khi chưa cập nhật STATE/HANDOFF,
khi nhật ký còn nguyên khuôn mẫu, và cả khi bản thân nó không hỏi được git.

## Đã xong

- [x] Bộ tài liệu quản trị + `CLAUDE.md` / `AGENTS.md` + 2 ADR
- [x] `baton status`, `baton start`
- [x] `baton end` — cửa gác thật, có 4 điều kiện, hỏng thì chặn chứ không cho qua
- [x] `baton adr new "tiêu đề"` — sinh ADR đúng khuôn, tự đánh số
- [x] Repo GitHub `togcoder/baton` + CI GitHub Actions xanh
- [x] 36 test

## Chưa xong (gần nhất trước)

- [ ] **`baton init` đang sinh ra tài liệu của chính Baton** — lỗi nặng, xem HANDOFF
- [ ] `init.py` và `adr.py` vừa đọc file vừa in màn hình, phá ranh giới trong ARCHITECTURE
- [ ] `baton pause` — nghi thức bỏ dở khi agent cạn token giữa chừng
- [ ] `baton start` tự nhận ra phiên trước bị cắt ngang (có sửa dở, không có nhật ký mới)
- [ ] Hook `SessionStart` cho Claude Code — tự nạp bối cảnh, khỏi gõ lệnh
- [ ] Đồng bộ GitHub Issues

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF dựa vào "file có thay đổi chưa commit". Đây là phép đo gián tiếp:
  nếu commit giữa phiên thì nó báo nhầm là chưa sửa. Chấp nhận tạm, cần cách đo tốt hơn.
- Baton mới chỉ được thử trên chính nó. `init` chưa từng chạy thật ở dự án khác — và đó
  đúng là chỗ nó đang hỏng.
- Danh tính git đặt ở mức repo (`togcoder`), chưa đặt toàn cục.
