# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s07
**Giai đoạn:** M2 — Tự động hoá nạp bối cảnh (Bắt đầu)

## Đang ở đâu

Phiên s07 mở đầu mốc M2 bằng tính năng `baton hook install` và `baton hook status`. Lệnh này cài đặt cấu hình hook `SessionStart` cho Claude Code vào `.claude/settings.json` của dự án, giúp tự động chạy `baton start` nạp bối cảnh mỗi khi mở phiên Claude Code mới mà không cần chủ dự án phải tự gõ lệnh.

Cơ chế cập nhật giữ nguyên các thiết lập sẵn có của người dùng trong `settings.json` và tránh trùng lặp cấu hình nếu chạy nhiều lần.

## Đã xong

- [x] M0: `status`, `start` — nền móng
- [x] M1: `end` (cửa gác), `init` (khuôn mẫu rỗng), `pause` (bỏ dở), `doctor` (khám sổ sách)
- [x] M2: `baton hook install` và `baton hook status` cho Claude Code
- [x] `docs/MODELS.md` — bảng theo dõi model AI
- [x] 66 tests xanh

## Chưa xong (gần nhất trước)

- [ ] Đưa `baton doctor` vào CI (GitHub Actions)
- [ ] Bổ sung luật "commit sớm từng mẩu" vào `CLAUDE.md`
- [ ] Hook tự nạp bối cảnh cho Antigravity / Gemini CLI
- [ ] Đồng bộ GitHub Issues
- [ ] Đóng gói `.exe` để chạy không cần Python

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF của `end` dựa vào git status.
- `.claude/settings.json` đã được tạo trong dự án và ghi nhận vào git.
- Danh tính git đặt ở mức repo (`togcoder`), chưa toàn cục.
