# Hiến pháp dự án — Baton

> File này gần như bất biến. Muốn đổi phải có ADR nêu rõ lý do.

## Một câu

**Baton là công cụ dòng lệnh giữ cho một dự án phần mềm được xây bởi nhiều model AI
luân phiên qua nhiều phiên không bị mất trí nhớ.**

## Vấn đề

Mỗi phiên làm việc với một model AI là một lần bắt đầu từ số không. Model không nhớ
phiên trước đã làm gì, tại sao lại chọn cách đó, đã thử gì và thất bại ra sao. Người
dùng phải kể lại bối cảnh mỗi lần — tốn thời gian, tốn token, và kể thiếu thì model
lặp lại sai lầm cũ hoặc lật ngược quyết định đã cân nhắc kỹ.

Git giải quyết được *"ai đã đổi gì"*. Nó không giải quyết được *"tại sao"* và
*"đang ở đâu"*. Khoảng trống đó là chỗ Baton đứng.

## Đối tượng

Người xây phần mềm bằng nhiều agent AI khác nhau — Claude Code, Codex, Cursor,
Gemini CLI — luân phiên qua nhiều phiên, nhiều tuần. **Kể cả người không biết lập trình.**

Chủ dự án đầu tiên chính là người dùng số 0: một người mới, đóng vai chủ sản phẩm
và người kiểm thử cuối, không đọc code. Nếu Baton không dùng được cho người đó thì
nó thất bại.

## Baton làm gì

1. **Giữ trí nhớ chung** dưới dạng file Markdown mà cả người lẫn model đều đọc được.
2. **Ép nghi thức mở/đóng phiên** — không cho một phiên kết thúc mà không để lại dấu vết.
3. **Nạp bối cảnh tự động** vào đầu mỗi phiên, để người dùng không phải kể lại.
4. **Ghi lại quyết định kèm lý do** (ADR), chống việc phiên sau lật quyết định phiên trước.
5. **Chuyển giao việc** giữa các phiên, mang theo cả feedback của chủ dự án.

## Baton KHÔNG làm gì (non-goals)

- **Không thay thế git.** Baton ngồi bên cạnh git, không bọc git, không giấu git đi.
- **Không phải công cụ quản lý dự án cho đội người.** Không sprint, không story point,
  không burndown chart.
- **Không tự gọi model AI.** Baton không tốn token, không cần API key. Nó chỉ chuẩn bị
  và lưu giữ bối cảnh; việc gọi model là của agent CLI mà người dùng đang dùng.
- **Không có giao diện web, không có server, không có tài khoản.** Chạy cục bộ, hết.
- **Không khoá dữ liệu vào định dạng riêng.** Xoá Baton đi thì toàn bộ tài liệu vẫn
  đọc và sửa tay được như thường.
- **Không đoán ý.** Baton nhắc và chặn, nhưng không tự viết nội dung thay con người/model.

## Thế nào là thành công

- Chủ dự án mở một phiên mới với một model chưa từng đụng vào dự án, gõ đúng một lệnh,
  và model đó biết ngay phải làm gì mà không cần hỏi lại gì.
- Sau 20 phiên, đọc `docs/journal/` là dựng lại được toàn bộ lịch sử suy nghĩ của dự án.
- Chủ dự án không phải nhắc lại một feedback nào tới lần thứ hai.

## Nguyên tắc thiết kế

1. **File là gốc, công cụ là phụ.** (ADR-0001)
2. **Nhàm chán là tính năng.** Thư viện chuẩn, không phụ thuộc, không phép màu.
3. **Chặn hơn là nhắc.** Nhắc nhở thì model sẽ bỏ qua; hãy làm cho việc sai trở nên khó.
4. **Tối đa 1 trang.** Tài liệu phình to sẽ không ai đọc — kể cả model.
