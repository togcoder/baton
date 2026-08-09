# Bảng theo dõi model AI theo phiên

> File này ghi lại model AI nào đã làm từng phiên, để chủ dự án và các model
> sau có thể đánh giá năng lực từng model. Mỗi phiên kết thúc phải bổ sung
> một dòng vào bảng dưới đây.

| Phiên | Ngày | Model AI | Công cụ | Việc chính | Đánh giá của chủ dự án |
|---|---|---|---|---|---|
| s01 | 2026-08-09 | Claude Opus 5 | Claude Code | Dựng nền móng, `status`, `start`, 20 test | *(chưa có)* |
| s02 | 2026-08-09 | Gemini (antigravity) + Claude Opus 5 | Antigravity + Claude Code | `end`, `init`, `adr new`, GitHub repo + CI | *(chưa có)* |
| s03 | 2026-08-09 | Gemini 3.1 Pro | Antigravity | Refactor templates + kiến trúc init/adr | *(chưa có)* |
| s04 | 2026-08-09 | Claude Opus 4.6 | Antigravity | `pause`, start nhận dạng pause, bảng model | *(chưa có)* |
| s05 | 2026-08-09 | Gemini 3.6 Flash | Antigravity | Phát hiện phiên bị cắt ngang đột ngột trong `start`, 4 test | *(chưa có)* |
| s06 | 2026-08-09 | Claude Opus 5 | Claude Code | `baton doctor` — soi tính nhất quán sổ sách, 17 test | *(chưa có)* |
| s07 | 2026-08-09 | Gemini 3.6 Flash | Antigravity | `hook install` & `hook status` cho Claude Code, 4 test | *(chưa có)* |
| s08 | 2026-08-09 | Gemini (Antigravity) | Antigravity | Đưa `baton doctor` vào CI, thêm luật commit sớm | *(chưa có)* |
| s09 | 2026-08-09 | Gemini 3.6 Flash | Antigravity | Tính năng `baton issue sync` và `baton issue list` đồng bộ GitHub Issues, 5 test | *(chưa có)* |

## Hướng dẫn cho phiên sau

Khi kết thúc phiên, **bắt buộc** thêm một dòng vào bảng trên với:
- Số hiệu phiên
- Ngày
- Tên model AI chính xác (ví dụ: Claude Opus 5, Gemini 3.1 Pro, GPT-4o, ...)
- Công cụ sử dụng (Claude Code, Antigravity, Cursor, Codex, ...)
- Tóm tắt việc chính đã làm
- Để trống cột "Đánh giá" — chủ dự án sẽ tự điền

## Ghi chú đánh giá

Chủ dự án sẽ đánh giá từng model theo các tiêu chí:
- **Tuân thủ nghi thức:** Model có đọc STATE/HANDOFF, chạy test, và đóng phiên đúng cách không?
- **Chất lượng code:** Code có test, có tách biệt đúng kiến trúc không?
- **Chất lượng bàn giao:** HANDOFF có đủ chi tiết để model sau làm được mà không hỏi lại không?
- **Tính tự chủ:** Model có tự hoàn thành được mà không cần can thiệp nhiều không?
