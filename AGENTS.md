# Hướng dẫn cho agent AI

Dự án này dùng **cùng một bộ luật cho mọi model AI**, bất kể bạn đang chạy trong
Claude Code, Codex, Cursor, Gemini CLI hay công cụ nào khác.

👉 **Đọc [`CLAUDE.md`](CLAUDE.md)** — đó là bản đầy đủ, và là nguồn duy nhất.

File này tồn tại vì mỗi công cụ đọc một tên file khác nhau. Nội dung không được
tách đôi: nếu bạn sửa luật, sửa trong `CLAUDE.md`.

## Tóm tắt 30 giây

1. Đọc `docs/STATE.md` và `docs/HANDOFF.md` trước khi làm gì.
2. Chạy `python -m pytest -q`. Đỏ thì sửa trước.
3. Làm đúng việc được giao trong `HANDOFF.md`, không mở rộng phạm vi.
4. Kết thúc: test xanh → cập nhật `STATE.md` → ghi `docs/journal/` → viết đè `HANDOFF.md`.
5. Chủ dự án **không đọc code**. Nói bằng ngôn ngữ người dùng, và đừng bao giờ
   báo "xong" khi test đang đỏ.
