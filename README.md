# Baton

Chuyền gậy tiếp sức giữa các phiên AI, **tự động**.

API Xingchi (`gpt-6.1-sol`) cắt mỗi phiên ở khoảng **100 request**. Sát mức đó
nó không báo lỗi, mà agent tự dưng không gọi được tool nữa. Trông như "mất quyền
thao tác repo", thật ra là hết hạn mức phiên.

Lệnh `relay` giải quyết chuyện đó: nó chạy công việc bằng nhiều phiên Codex mới
nối tiếp nhau. Phiên trước ghi tiến độ, phiên sau đọc rồi làm tiếp, cho tới khi
xong. Không cần ai ngồi trông, không phải tả lại đặc tính API cho agent nào nữa.

> Bản cũ của Baton (CLI Python ghi nhớ dự án bằng tay qua `STATE.md`, `HANDOFF.md`)
> vẫn còn trong lịch sử git ở tag [`baton-v1`](https://github.com/togcoder/baton/tree/baton-v1).

## Cài đặt (mỗi máy một lần)

Cần có sẵn: [Codex CLI](https://github.com/openai/codex) (`npm i -g @openai/codex`),
git, và `gh` nếu muốn làm việc với GitHub.

```powershell
gh repo clone togcoder/baton
cd baton
powershell -ExecutionPolicy Bypass -File install.ps1
```

Bộ cài sẽ:

1. Chép `relay.ps1` vào `~\.local\bin` và thêm thư mục này vào PATH.
2. Hỏi key Xingchi rồi lưu vào biến môi trường `XINGCHI_API_KEY`. Key **không**
   nằm trong file nào.
3. Ghi luật dùng relay ([`relay-rule.md`](relay-rule.md)) vào file luật chung
   của các app agent có trên máy:

   | App | File luật chung |
   |---|---|
   | Codex | `~\.codex\AGENTS.md` |
   | Antigravity | `~\.gemini\GEMINI.md` |
   | DeepSeek Harness | `~\.dsh\AGENTS.md` |
   | OpenCode | `~\.config\opencode\AGENTS.md` |
   | Claude Code | `~\.claude\CLAUDE.md` |

Chạy lại bộ cài bao nhiêu lần cũng được: nó thay khối luật cũ chứ không chép thêm.

## Dùng

**Cách 1: không làm gì đặc biệt.** Mở chat mới với agent (Codex, DSH, Claude Code…)
và giao việc như thường. Việc lớn thì agent tự gọi `relay`. Muốn chắc ăn thì
thêm câu *"dùng relay nhé"*.

**Cách 2: tự gõ**, trong thư mục dự án:

```powershell
relay "Sửa hết lỗi test trong repo này, chạy lại test, commit." -Window
```

| Lệnh | Ý nghĩa |
|---|---|
| `relay "việc"` | Chạy ngay trong cửa sổ hiện tại |
| `relay "việc" -Window` | Mở cửa sổ riêng, trả về ngay (agent nên dùng cách này) |
| `relay "việc" -Worktree` | Làm trong một bản sao riêng (git worktree + nhánh mới) cạnh repo |
| `relay .\viec.md` | Lấy mô tả việc từ file |
| `relay` | Chạy tiếp việc đang dở trong thư mục này |
| `relay -Status` | Relay ở thư mục này có **thật sự** đang chạy không, đang ở leg mấy, kèm đầu `HANDOFF.md` |
| `-Effort xhigh` | Mức suy nghĩ: `medium`, `high` (mặc định), `xhigh`, `max` |

## Nó chạy thế nào

1. Mô tả việc được lưu vào `.relay\TASK.md`.
2. **Leg 1**: một phiên Codex mới trên Xingchi. Nó làm việc, commit từng bước,
   ghi tiến độ vào `.relay\HANDOFF.md`.
3. Gần request 100, phiên bị cắt. Relay mở **leg 2**: phiên mới đọc `HANDOFF.md`
   và `git log`, làm tiếp, không làm lại phần đã xong.
4. Cứ thế cho tới khi dòng đầu `HANDOFF.md` là `STATUS: DONE`.
5. Nếu cần bạn quyết định, dòng đầu là `STATUS: BLOCKED: <câu hỏi>`. Sửa dòng đó
   thành câu trả lời rồi gõ `relay`.
6. Hai leg liền không tiến triển gì thì relay tự dừng, để khỏi đốt request vô ích.

Xem tiến độ bất cứ lúc nào: `relay -Status` trong thư mục đó, hoặc mở `.relay\HANDOFF.md`.

### Vì sao `-Window` khởi chạy qua WMI

Antigravity và Codex chạy mỗi lệnh của agent trong một *job object*. Lệnh kết
thúc là cả cây tiến trình của nó bị giết, kể cả cửa sổ con mở bằng
`Start-Process`. Vì vậy relay mở cửa sổ qua WMI (`Win32_Process.Create`): cửa sổ
đó không thuộc job của agent nên sống tiếp. Relay chỉ báo `RUNNING` sau khi cửa sổ
mới đã thật sự vào vòng lặp, và ghi pid vào `.relay\RUNNING` để `-Status` kiểm
được. Relay thứ hai trong cùng thư mục sẽ bị từ chối.

## Nhiều agent cùng lúc

- **Mỗi thư mục chỉ một bên được ghi tại một thời điểm.** Hai agent cùng sửa một
  thư mục sẽ ghi đè nhau, commit lẫn đồ dở của nhau.
- Muốn relay làm việc trong khi bạn hoặc agent khác vẫn dùng repo đó, thêm
  `-Worktree`. Relay tạo thư mục `<repo>-relay-<ngày-giờ>` cạnh repo, kèm nhánh
  cùng tên. Xong thì merge nhánh đó.
- Nhiều relay chạy song song ở nhiều thư mục là bình thường. Mỗi leg có hạn mức
  100 request riêng. Chạy nhiều cùng lúc thì Xingchi chậm đi.

## Relay để lại gì

- Thư mục `.relay\` trong thư mục làm việc: `TASK.md`, `HANDOFF.md`, và `RUNNING`
  trong lúc relay chạy. Nó tự được loại khỏi git
  qua `.git\info\exclude`, không đụng `.gitignore` của bạn.
- Codex tự lưu nhật ký mỗi phiên vào `~\.codex\sessions`, khoảng 0,6 MB cho một
  phiên dùng hết 100 request.
- Với `-Window`: một cửa sổ PowerShell còn mở sau khi xong, tự đóng.

## Lưu ý

- Mỗi leg dùng cấu hình Codex trên máy (`~\.codex\config.toml`). Nếu cấu hình đó
  là `danger-full-access` và không hỏi duyệt thì leg có toàn quyền trên máy.
- Xingchi chỉ nhận các app lập trình có tên trong danh sách của họ (Codex, Claude
  Code, OpenCode, DeepSeek Harness, Cline, Kilo, Roo…). Gọi thẳng bằng script sẽ bị
  từ chối (`403 client_not_allowed`). Antigravity không có trong danh sách đó.

## Kiểm tra

```powershell
powershell -ExecutionPolicy Bypass -File test.ps1
```

Test dùng một `codex` giả nên không tốn request. CI chạy lại test này mỗi lần push.
