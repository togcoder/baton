[English](README.md) | **Tiếng Việt**

# Baton

Chuyền gậy tiếp sức giữa các phiên AI, **tự động**.

API Xingchi (`gpt-6.1-sol`) cắt mỗi phiên ở khoảng **100 request**. Sát mức đó
nó không báo lỗi, mà agent tự dưng không gọi được tool nữa. Trông như "mất quyền
thao tác repo", thật ra là hết hạn mức phiên.

Lệnh `relay` giao **một việc con** cho một "worker" Xingchi: nhiều phiên Codex mới
nối tiếp nhau, phiên trước ghi tiến độ, phiên sau đọc rồi làm tiếp. Agent lớn
(Claude Code, Codex…) là **người giám sát**: chia việc, chờ worker xong, đọc báo
cáo và diff, chạy lại lệnh kiểm tra, rồi nhận hoặc trả lại kèm góp ý.

Agent chỉ giao việc cho Xingchi khi **bạn bảo** ("giao cho xingchi", "dùng relay",
"để model nhỏ làm"). Ra lệnh bình thường thì agent tự làm.

> Bản cũ của Baton (CLI Python ghi nhớ dự án bằng tay qua `STATE.md`, `HANDOFF.md`)
> vẫn còn trong lịch sử git ở tag [`baton-v1`](https://github.com/togcoder/baton/tree/baton-v1).

## Cài đặt (mỗi máy một lần)

Cần có sẵn: [Node.js](https://nodejs.org), git, và `gh` nếu muốn làm việc với GitHub.
Codex cho worker thì bộ cài tự tải, không đụng tới đăng nhập, cấu hình hay lịch sử Codex
bạn đang dùng (chỉ thêm luật relay vào `~\.codex\AGENTS.md`).

```powershell
gh repo clone togcoder/baton
cd baton
powershell -ExecutionPolicy Bypass -File install.ps1
```

Bộ cài sẽ:

1. Chép `relay.ps1` vào `~\.local\bin` và thêm thư mục này vào PATH.
2. Hỏi key Xingchi rồi lưu vào biến môi trường `XINGCHI_API_KEY`. Key **không**
   nằm trong file nào.
3. Tải Codex mới nhất cho worker vào `~\.relay\cli`.
4. Ghi luật dùng relay ([`relay-rule.md`](relay-rule.md)) vào file luật chung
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

**Cách 1: bảo agent giao việc.** Trong chat với agent (Claude Code, Codex…), nói
rõ *"giao cho xingchi làm, bạn giám sát"*. Agent sẽ (theo luật trong
[`relay-rule.md`](relay-rule.md)):

1. Chia việc thành các việc con cỡ ~50 lần gọi tool, mỗi việc kèm một lệnh kiểm tra.
2. `relay "<việc con>" -Check "<lệnh kiểm tra>" -Window`
3. `relay -Wait -Minutes 9` để chờ (Claude Code chạy lệnh này ngầm và được báo
   khi xong; app khác gọi lại nếu chưa xong).
4. Đọc báo cáo, xem `git diff`, tự chạy lại lệnh kiểm tra. Đạt thì nhận, chưa
   đạt thì `relay "Fix: <góp ý cụ thể>" ... -Window`.
5. Báo bạn kết quả kèm bằng chứng đã kiểm.

Không nói gì thì agent tự làm, không gọi relay.

**Cách 2: tự gõ**, trong thư mục dự án:

```powershell
relay "Sửa hết lỗi test trong repo này, commit." -Check "npm test" -Window
relay -Wait
```

| Lệnh | Ý nghĩa |
|---|---|
| `relay "việc"` | Chạy ngay trong cửa sổ hiện tại |
| `relay "việc" -Window` | Chạy trong cửa sổ riêng thu nhỏ, trả về ngay (agent nên dùng cách này). Xong thì cửa sổ tự đóng |
| `-Check "lệnh"` | Lệnh PowerShell chứng minh việc xong. Worker phải làm nó qua; relay tự chạy lại khi worker báo xong |
| `relay -Wait -Minutes 30` | Chờ worker xong (tối đa 30 phút) rồi in báo cáo. Mã thoát: 0 xong và kiểm đạt, 2 bị chặn, 3 vẫn đang chạy, 1 còn lại |
| `relay -Status` | In báo cáo ngay, không chờ |
| `relay "việc" -Worktree` | Làm trong một bản sao riêng (git worktree + nhánh mới) cạnh repo |
| `relay .\viec.md` | Lấy mô tả việc từ file |
| `relay` | Chạy tiếp việc đang dở trong thư mục này |
| `-Effort xhigh` | Mức suy nghĩ: `medium`, `high` (mặc định), `xhigh`, `max` |
| `-Model gpt-6.3-astra` | Thử model này trước. Bình thường không cần, relay tự chọn |

Báo cáo gồm: đang chạy hay đã xong (`DONE`, `BLOCKED: <câu hỏi>`, `STALLED`,
`MAXLEGS`, `REFUSED: <lý do Xingchi từ chối>`), kết quả lệnh kiểm tra kèm output nếu trượt, các commit và diffstat
từ lúc bắt đầu việc con, đầu `HANDOFF.md`.

## Nó chạy thế nào

1. Mô tả việc được lưu vào `.relay\TASK.md`.
2. **Leg 1**: một phiên Codex mới trên Xingchi. Nó làm việc, commit từng bước,
   ghi tiến độ vào `.relay\HANDOFF.md`.
3. Gần request 100, phiên bị cắt. Relay mở **leg 2**: phiên mới đọc `HANDOFF.md`
   và `git log`, làm tiếp, không làm lại phần đã xong.
4. Cứ thế cho tới khi dòng đầu `HANDOFF.md` là `STATUS: DONE`. Relay **tự chạy
   lệnh `-Check`**, không tin lời worker, rồi ghi kết quả vào `.relay\RESULT`
   và `.relay\CHECK.txt`.
5. Nếu cần quyết định, dòng đầu là `STATUS: BLOCKED: <câu hỏi>`. Người giám sát
   (hoặc bạn) trả lời bằng một việc con mới.
6. Hai leg liền không tiến triển gì thì relay tự dừng, để khỏi đốt request vô ích.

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
  `relay-<ngày-giờ>`. Xem báo cáo trong thư mục mới đó; xong thì merge nhánh.
- Nhiều relay chạy song song ở nhiều thư mục là bình thường. Mỗi leg có hạn mức
  100 request riêng. Chạy nhiều cùng lúc thì Xingchi chậm đi.

## Relay để lại gì

- Thư mục `.relay\` trong thư mục làm việc: `TASK.md`, `HANDOFF.md`, `BASE`,
  `CHECK_CMD`, `RESULT`, `CHECK.txt`, và `RUNNING` trong lúc relay chạy. Nó tự được loại khỏi git
  qua `.git\info\exclude`, không đụng `.gitignore` của bạn.
- Codex của worker lưu cấu hình và lịch sử phiên trong `~\.relay\codex`. Lịch sử,
  đăng nhập và cấu hình Codex của bạn (`~\.codex`) không bị đụng tới.
- Với `-Window`: không để lại cửa sổ nào, nó tự đóng khi relay kết thúc.

## Worker giỏi gì, yếu gì

Rút ra từ một lô việc thật (Xingchi, mức `max`):

- **Giỏi:** phát hiện phiếu hay hợp đồng sai trước khi viết mã; commit bài tái
  hiện lỗi trước; làm sạch việc khó nhiều tầng (C#, SQL, giao diện); máy khởi
  động lại giữa chừng vẫn chạy tiếp được.
- **Yếu:** `DONE` chỉ có nghĩa là lệnh kiểm đã đạt. Worker hay làm cho đạt đúng
  câu chữ (giấu nút để hàng đủ thấp), không tự xem ảnh mình chụp, sót bài test
  phụ thuộc, ghi file sai bảng mã thành `?`, và gọi lỗi do chính nó gây ra là
  "không liên quan".
- Khoảng một nửa số lượt sạch ngay lần đầu.

Vì vậy mỗi việc con cần danh sách "Done when" đo được và lệnh kiểm đo cả đầu ra.
Luật của worker bắt nó ghi bằng chứng cho từng mục, chạy cả test phụ thuộc, xem
ảnh, ghi UTF-8, và chứng minh lỗi "không liên quan" bằng commit gốc. Người giám
sát vẫn phải tự đọc diff, xem ảnh và chạy cả bộ test trước khi nhận.

## Lưu ý

- **Vì sao mở Codex trong cửa sổ:** Xingchi chỉ nhận "client lập trình tương tác chính
  thức bản mới nhất". `codex exec` và OpenCode đều bị `403` (đo ngày 31/12/2026).
  Relay mở Codex thật, không sửa gì, không giả danh client khác. Bạn xem được
  worker đang làm gì trong cửa sổ đó. Relay đọc file phiên mà Codex tự ghi để biết
  lượt đã xong, rồi đóng cửa sổ.
- **Hai Codex tách hẳn nhau:** worker dùng chương trình và nhà riêng trong `~\.relay`.
  Codex bạn đăng nhập bằng tài khoản ChatGPT giữ nguyên phiên bản, đăng nhập, cấu hình
  và lịch sử. Nếu Xingchi đòi bản mới hơn, chạy lại `install.ps1` để cập nhật Codex
  của worker.
- **Rủi ro:** relay là chạy tự động, còn thông báo của Xingchi nói "tương tác". Họ có
  thể chặn tiếp hoặc phạt key; muốn chắc thì hỏi người bán. Bị từ chối
  thì relay dừng ngay sau phiên đầu và báo `REFUSED: <lý do>`, không để worker đứng im.
- **Luật của Xingchi (31/12/2026):** chỉ nhận Codex chính hãng từ 0.150; cấm cổng
  trung gian, công cụ sửa lịch sử chat, xoay vòng nhiều tài khoản; hay gửi câu hỏi
  thử hoặc đo IQ model sẽ bị khoá key. Vì vậy relay không gửi câu thử nào, phiên nào
  cũng là việc thật.
- **Xingchi đổi model (Sol, Astra hay tên mới):** Codex của
  worker tự lưu danh sách model Xingchi đang mở; relay đọc danh sách đó và chọn (ưu
  tiên Sol, rồi Astra). Nếu model biến mất giữa chừng, leg sau tự chọn lại và làm tiếp từ
  `HANDOFF.md`. Báo cáo ghi rõ `model:` nào đã làm. Không model nào trả lời thì báo
  `REFUSED` kèm lý do của từng model. Nếu Xingchi tráo model mà vẫn giữ tên cũ thì
  relay không biết được; lệnh kiểm và việc duyệt vẫn là chốt chặn.
- Worker chạy Codex với `--dangerously-bypass-approvals-and-sandbox`: không hỏi, không
  sandbox, nên nó gần như có toàn quyền trên máy.
- **Antigravity và DeepSeek Harness không gọi thẳng Xingchi được** (`403
  client_not_allowed`, đo ngày 30/12/2026, DSH cả 0.3.0 lẫn 0.4.0). Trong hai app đó,
  chọn một model khác làm agent chính, rồi bảo nó "giao cho xingchi": nó gọi relay,
  và worker Codex làm việc với Xingchi.

## Kiểm tra

```powershell
powershell -ExecutionPolicy Bypass -File test.ps1
```

Test dùng một Codex giả nên không tốn request. CI chạy lại test này mỗi lần push.
