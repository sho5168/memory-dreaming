# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Plugin dọn dẹp bộ nhớ riêng của Claude Code một cách an toàn.** Kiểm tra bằng con số: chỉ mục quá dài, liên kết hỏng, trùng lặp, mâu thuẫn và mục cũ; tạo bản sao lưu rồi chỉ áp dụng những thay đổi bạn đã duyệt.

> Dành cho người không có thư mục bộ nhớ (như one-memory). Chỉ xử lý bộ nhớ tích hợp mà Claude Code tự ghi (`~/.claude/projects/<project>/memory/`). Phiên bản này chỉ hỗ trợ Claude Code (Gemini, Codex và ứng dụng đám mây sẽ có ở các phiên bản sau).

> Ghi chú dịch thuật: bản tiếng Nhật [README.md](README.md) là bản gốc. Đây là bản dịch và có thể chậm hơn bản gốc.

## Chức năng

![Luồng: bộ nhớ Claude Code, kiểm tra, kế hoạch, duyệt, áp dụng. Sao lưu trước khi áp dụng và ghi chú cũ được chuyển vào archive](docs/images/flow.svg)

Khi khởi động, Claude Code chỉ đọc 200 dòng đầu hoặc 25KB đầu của `MEMORY.md`. Khi bộ nhớ lớn dần, ghi chú cũ và nội dung trùng lặp đẩy chỉ mục vượt giới hạn và những ký ức quan trọng bị mất. Skill `dream` dọn dẹp theo thứ tự sau.

- **Kiểm tra**: Python đếm độ dài chỉ mục, liên kết hỏng, tệp mồ côi, trùng lặp, ứng viên mâu thuẫn và mục cũ (chỉ đọc)
- **Lập kế hoạch**: AI soạn đề xuất gộp trùng lặp, rút gọn chỉ mục, chuyển chi tiết vào tệp chủ đề và cho các ghi chú cũ nghỉ hưu. Mâu thuẫn không tự sửa mà sẽ hỏi bạn
- **Duyệt**: hiển thị unified diff. Chưa ghi gì cho đến khi bạn đồng ý
- **Áp dụng**: sao lưu trước rồi mới ghi. Tệp không bao giờ bị xóa mà được chuyển vào `archive/`
- **Chạy hằng đêm**: khi bạn ngủ, nó làm phần kiểm tra và kế hoạch, sáng ra chờ bạn duyệt

Claude Code cũng có cách gộp bộ nhớ tích hợp sẵn. Plugin này khác ở bốn điểm: chạy theo lịch, an toàn (sao lưu, diff, không bao giờ xóa), báo cáo kiểm tra có số liệu và mặc định phải được duyệt.

## Cam kết an toàn

- Luôn sao lưu trước mọi thay đổi (giữ 10 bản mới nhất trong `~/.claude/memory-dreaming/backups/`)
- Không bao giờ xóa tệp. Ghi chú bị loại được chuyển vào thư mục theo ngày trong `archive/` và được đánh dấu
- Mặc định là dry-run. Bạn xem diff và chỉ áp dụng sau khi duyệt. Tự động áp dụng chỉ khi chính bạn bật
- Không ghi trong lúc có phiên làm việc. Từ chối áp dụng nếu có tệp thay đổi trong 10 phút gần nhất hoặc sau khi lập kế hoạch
- Nội dung bộ nhớ chỉ được coi là dữ liệu. Chỉ dẫn viết trong đó không được làm theo

## Các mục kiểm tra

| Mục | Ý nghĩa |
|---|---|
| Độ dài chỉ mục | `MEMORY.md` có vượt giới hạn (200 dòng, 25KB) không. Phần thừa không được nạp khi khởi động |
| Liên kết hỏng | Một mục trong chỉ mục trỏ tới tệp không tồn tại |
| Tệp mồ côi | Tệp chủ đề không có trong chỉ mục |
| Trùng lặp | Các tệp có nội dung giống hoặc gần giống |
| Ứng viên mâu thuẫn | Cặp tệp có thể mâu thuẫn (chỉ là ứng viên; con người quyết định) |
| Frontmatter | Thiếu name, description hoặc type, hoặc type không hợp lệ |
| Tệp quá lớn | Tệp dài đến mức chiếm ngữ cảnh mỗi lần đọc |
| Ngày cũ | Tệp chỉ chứa các ngày đã cũ |

## Cài đặt (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Sau khi cài, hãy nói "dọn dẹp bộ nhớ" và nó sẽ bắt đầu bằng kiểm tra. Chỉ muốn kiểm tra thì chạy `python scripts/memory_check.py`. Cần Python 3.9 trở lên (chỉ dùng thư viện chuẩn, không cần cài thêm).

## Tự động chạy

Sau khi cài, các hook tự làm việc. Khi bắt đầu phiên, plugin kiểm tra bộ nhớ ở chế độ chỉ đọc (mỗi dự án tối đa một lần trong 20 giờ) và chỉ gửi cho Claude một ghi chú ngắn khi cần dọn. Claude sẽ hỏi một lần, vào lúc tạm dừng tự nhiên trong yêu cầu của bạn, xem có muốn dọn không. Khi kết thúc phiên, nó chỉ ghi lại thời gian. Hook không thay đổi gì: việc dọn thật vẫn do skill `dream` làm, có bản sao lưu và sự đồng ý của bạn. Khi mục lục vượt giới hạn và nội dung đang bị bỏ rơi, nó báo ngay mà không chờ khoảng 20 giờ.

Để tắt, hãy ghi nội dung sau vào `~/.claude/memory-dreaming/settings.json` (nằm dưới `CLAUDE_CONFIG_DIR` nếu bạn dùng). Chạy hằng đêm giờ là tùy chọn.

```
{"hooks": false}
```

## Chạy mỗi đêm

Plugin không có đồng hồ riêng. Hãy gọi nó từ tác vụ định kỳ của Claude Code hoặc từ cron. Đêm nào Mac đóng nắp thì bỏ qua và bắt kịp ở lần máy thức dậy tiếp theo. Xem [docs/scheduling.md](docs/scheduling.md).

## Quan hệ với one-memory

Nếu bạn muốn một thư mục bộ nhớ đầy đủ (nhật ký, nhật ký quyết định, hồ sơ, v.v.), hãy dùng [one-memory](https://github.com/sho5168/one-memory). Việc dọn dẹp ban đêm của nó nằm ngay trong one-memory, nên không cần plugin này. Chỉ cài một trong hai.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `skills/dream/SKILL.md` | Quy trình (kiểm tra, lập kế hoạch, duyệt, áp dụng) |
| `hooks/hooks.json` | Hook bắt đầu và kết thúc phiên (kiểm tra và ghi chú tự động) |
| `scripts/` | Các công cụ (chỉ thư viện chuẩn): tìm bộ nhớ, kiểm tra, sao lưu, áp dụng |
| `docs/scheduling.md` | Thiết lập chạy hằng đêm |

## Phát triển

```
python -X utf8 -m unittest discover -s tests -v
```

## Giấy phép

MIT ([LICENSE](LICENSE))
