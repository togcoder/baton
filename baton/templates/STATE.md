# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s01
**Giai đoạn:** M0 — Dựng nền móng

## Đang ở đâu

Nền móng đã dựng xong. Repo git đã khởi tạo, bộ tài liệu quản trị đã có, khung
Python đã chạy, test xanh. Lệnh `baton status` và `baton start` đã hoạt động thật:
đọc được tài liệu trong dự án và in ra bối cảnh mở phiên.

Baton hiện đang tự quản lý chính nó — thư mục `docs/` này vừa là tài liệu của dự án,
vừa là dữ liệu thử nghiệm của công cụ.

## Đã xong

- [x] Repo git, `.gitignore`, quy ước commit `[sNN][vùng]`
- [x] Bộ tài liệu quản trị: CHARTER, ARCHITECTURE, STATE, HANDOFF, BACKLOG
- [x] `CLAUDE.md` + `AGENTS.md` — luật chơi cho mọi model
- [x] ADR-0001 (file là gốc), ADR-0002 (chọn Python)
- [x] Khung Python: `pyproject.toml`, gói `baton/` ở thư mục gốc, chạy không cần cài đặt
- [x] `baton status` — dự án đang ở đâu, thiếu file gì
- [x] `baton start` — in bối cảnh mở phiên (STATE + HANDOFF + việc cần làm)
- [x] CI GitHub Actions chạy pytest mỗi lần push

## Chưa xong (gần nhất trước)

- [ ] `baton end` — ép nghi thức đóng phiên, sinh nhật ký, viết đè HANDOFF
- [ ] `baton init` — dựng khung này trong một dự án bất kỳ khác
- [ ] Hook `SessionStart` cho Claude Code — tự nạp bối cảnh, không cần gõ lệnh
- [ ] `baton adr new` — tạo ADR mới đúng khuôn
- [ ] Đồng bộ GitHub Issues

## Nợ kỹ thuật / rủi ro đã biết

- Số hiệu phiên (`sNN`) hiện đang gõ tay. Cần `baton` tự suy ra từ `docs/journal/`.
- Chưa có repo trên GitHub, chưa cài `gh`. CI đã viết nhưng chưa từng chạy thật.
- Chưa xác minh Baton hoạt động trên một dự án khác ngoài chính nó.
