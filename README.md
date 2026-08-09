# Baton

Giữ trí nhớ chung cho một dự án phần mềm được xây bởi **nhiều model AI luân phiên
qua nhiều phiên**.

Mỗi phiên làm việc với một model AI là một lần bắt đầu từ số không: nó không nhớ phiên
trước đã làm gì, tại sao lại chọn cách đó, đã thử gì và thất bại ra sao. Git trả lời
được *"ai đã đổi gì"* nhưng không trả lời được *"tại sao"* và *"đang ở đâu"*.
Baton lấp khoảng trống đó.

## Dùng thế nào

```bash
python -m baton status
```

```bash
python -m baton start
```

`status` cho biết dự án đang ở đâu. `start` in ra toàn bộ bối cảnh một model cần để
bắt đầu làm việc mà không phải hỏi lại gì.

Không cần cài đặt. Chỉ cần Python 3.11 trở lên.

## Chạy test

```bash
python -m pytest -q
```

## Trí nhớ nằm ở đâu

Toàn bộ trong `docs/`, dạng Markdown thường — **không có cơ sở dữ liệu, không có
định dạng riêng**. Xoá Baton đi thì mọi thứ vẫn đọc và sửa tay được như thường
(xem [ADR-0001](docs/decisions/ADR-0001-file-la-goc.md)).

| File | Vai trò |
|---|---|
| [`docs/CHARTER.md`](docs/CHARTER.md) | Hiến pháp: xây gì, cho ai, **không** làm gì |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Bản đồ hệ thống |
| [`docs/STATE.md`](docs/STATE.md) | Trạng thái sống — đọc đầu phiên, ghi cuối phiên |
| [`docs/HANDOFF.md`](docs/HANDOFF.md) | Cây gậy tiếp sức giữa hai phiên |
| [`docs/decisions/`](docs/decisions/) | Quyết định kèm lý do |
| [`docs/journal/`](docs/journal/) | Nhật ký từng phiên |

Luật chơi cho model AI nằm ở [`CLAUDE.md`](CLAUDE.md).
