# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s09
**Giai đoạn:** M4 — Đồng bộ GitHub Issues

## Đang ở đâu

Phiên s09 đã triển khai nhóm lệnh `baton issue` (`sync` và `list`). Tự động tải các Open Issues từ GitHub API thông qua thư viện chuẩn `urllib.request` (tuân thủ ADR-0002) và lưu vào `docs/ISSUES.md` (tuân thủ ADR-0001) để các agent và người dùng có thể xem danh sách công việc offline.

## Đã xong

- [x] M0: `status`, `start` — nền móng
- [x] M1: `end` (cửa gác), `init` (khuôn mẫu rỗng), `pause` (bỏ dở), `doctor` (khám sổ sách)
- [x] M2: `baton hook install` và `baton hook status` cho Claude Code
- [x] M4: `baton issue sync` & `baton issue list` đồng bộ GitHub Issues
- [x] Đưa `baton doctor` vào CI (GitHub Actions)
- [x] Bổ sung luật "commit sớm từng mẩu" vào `CLAUDE.md`
- [x] 71 tests xanh

## Chưa xong (gần nhất trước)

- [ ] Hook tự nạp bối cảnh cho Antigravity / Gemini CLI
- [ ] Đóng gói `.exe` để chạy không cần Python

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF của `end` dựa vào git status.
- `.claude/settings.json` đã được tạo trong dự án và ghi nhận vào git.
- Danh tính git đặt ở mức repo (`togcoder`), chưa toàn cục.
