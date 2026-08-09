# Kiến trúc

## Ý tưởng cốt lõi

Baton là **một lớp mỏng đọc/ghi file Markdown**. Không có cơ sở dữ liệu, không có
trạng thái ẩn, không có tiến trình chạy nền. Toàn bộ "trí nhớ" của dự án nằm trong
`docs/`, ở dạng người đọc được.

```
        Người dùng                     Model AI
             │                             │
             └──────────┬──────────────────┘
                        ▼
                 lệnh `baton`
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
    workspace       session          render
   (tìm gốc,      (vòng đời         (dựng bối
    đọc file)      phiên)            cảnh)
        └───────────────┼───────────────┘
                        ▼
                  docs/*.md
             (nguồn sự thật duy nhất)
                        │
                        ▼
                    git / GitHub
              (lịch sử + hàng đợi việc)
```

## Module

| Module | Trách nhiệm | Không được làm |
|---|---|---|
| `baton/workspace.py` | Tìm thư mục gốc dự án, đọc/ghi tài liệu, biết file nào bắt buộc | Không chứa logic nghiệp vụ |
| `baton/session.py` | Vòng đời phiên: mở, đóng, đánh số, kiểm tra điều kiện | Không tự in ra màn hình |
| `baton/render.py` | Biến dữ liệu thành chữ tiếng Việt cho người/model đọc | Không đọc file, không quyết định gì |
| `baton/cli.py` | Phân tích tham số dòng lệnh, nối các module trên | Không chứa logic, chỉ điều phối |
| `baton/templates/` | Khuôn mẫu Markdown | — |

**Ranh giới quan trọng:** module nào đọc file thì không in ra màn hình, module nào
in ra màn hình thì không đọc file. Nhờ vậy test không cần giả lập màn hình, và hai
phiên khác nhau sửa hai module khác nhau sẽ không giẫm chân nhau.

## Quy ước

- **Tìm gốc dự án:** đi ngược lên cây thư mục cho tới khi thấy `docs/CHARTER.md`.
- **Đánh số phiên:** đếm file trong `docs/journal/`, tên dạng `YYYY-MM-DD-sNN.md`.
- **Mã hoá:** mọi thao tác file dùng `encoding="utf-8"`, không có ngoại lệ.
- **Đường dẫn:** luôn dùng `pathlib.Path`. Không nối chuỗi.
- **Lỗi:** ném ngoại lệ riêng của Baton, `cli.py` bắt và dịch sang tiếng Việt.

## Kiểm thử

- Mọi test chạy trên thư mục tạm (`tmp_path` của pytest), không đụng vào dự án thật.
- Không cần `pip install`: gói `baton/` nằm ngay thư mục gốc, không dùng layout `src/`.
- Test là cổng chất lượng **duy nhất** — chủ dự án không đọc code, nên test đỏ
  đồng nghĩa với chưa xong.

## Lộ trình

| Mốc | Nội dung | Trạng thái |
|---|---|---|
| **M0** | Nền móng, `status`, `start` | ✅ xong |
| **M1** | `end`, `init`, đánh số phiên tự động | tiếp theo |
| **M2** | Hook tự nạp bối cảnh cho Claude Code và các agent CLI khác | |
| **M3** | `adr new`, `task`, `doctor` (kiểm tra tính nhất quán) | |
| **M4** | Đồng bộ GitHub Issues, tóm tắt PR | |
| **M5** | Thống kê: phiên nào làm được gì, phát hiện phiên rỗng | |
