# Trạng thái hiện tại

**Cập nhật:** 2026-08-09 · phiên s08
**Giai đoạn:** M2 — Tự động hoá nạp bối cảnh (Tiếp tục)

## Đang ở đâu

Phiên s08 đã tích hợp `baton doctor` vào CI workflow để đảm bảo sổ sách dự án luôn được duy trì ở trạng thái hợp lệ trên mọi PR. Đồng thời, bổ sung luật "Commit sớm từng mẩu" vào hiến pháp `CLAUDE.md` nhằm bảo vệ công sức tránh lãng phí token giữa chừng.

## Đã xong

- [x] M0: `status`, `start` — nền móng
- [x] M1: `end` (cửa gác), `init` (khuôn mẫu rỗng), `pause` (bỏ dở), `doctor` (khám sổ sách)
- [x] M2: `baton hook install` và `baton hook status` cho Claude Code
- [x] Đưa `baton doctor` vào CI (GitHub Actions)
- [x] Bổ sung luật "commit sớm từng mẩu" vào `CLAUDE.md`
- [x] `docs/MODELS.md` — bảng theo dõi model AI
- [x] 66 tests xanh

## Chưa xong (gần nhất trước)

- [ ] Hook tự nạp bối cảnh cho Antigravity / Gemini CLI
- [ ] Đồng bộ GitHub Issues
- [ ] Đóng gói `.exe` để chạy không cần Python

## Nợ kỹ thuật / rủi ro đã biết

- Cửa gác STATE/HANDOFF của `end` dựa vào git status.
- `.claude/settings.json` đã được tạo trong dự án và ghi nhận vào git.
- Danh tính git đặt ở mức repo (`togcoder`), chưa toàn cục.
