# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Plugin dọn dẹp thư mục bộ nhớ tạo bằng one-memory trong đêm.** Nó bổ sung những mục nhật ký bạn quên viết, chuyển điều đã học vào thư mục bộ nhớ, kiểm tra trùng lặp, tệp quá lớn và mâu thuẫn, rồi dựng lại mục lục và chỉ mục (dọn dẹp ban đêm = "dreaming").

> Kỹ năng `dreaming` được tách ra từ [one-memory](https://github.com/sho5168/one-memory) để có thể cài riêng. Nó không có việc đọc/ghi bộ nhớ trong hội thoại, thiết lập ban đầu hay hook. Đây là thành phần **chỉ làm việc dọn dẹp ban đêm**. (Bản hướng dẫn được viết bằng tiếng Nhật.)

> Lưu ý về bản dịch: bản tiếng Nhật [README.md](README.md) là bản gốc. Văn bản này là bản dịch và có thể cập nhật chậm hơn một chút.

## Nó làm gì

![Luồng dọn dẹp ban đêm: bổ sung nhật ký, chuyển điều đã học, dọn dẹp, ghi ghi chú xác nhận, dựng lại mục lục và boot.md, báo cáo](docs/images/nightly-pass.svg)

Theo `skills/dreaming/SKILL.md`, tác tử thực hiện:

1. **Bổ sung**: tìm các hội thoại còn thiếu trong mục "Nhật ký hoạt động" của nhật ký từ log hội thoại trên máy và điền vào (`scripts/diary_backfill.py`; chỉ Claude Code; không lưu toàn văn hội thoại)
2. **Chuyển điều đã học**: từ log nhật ký sang `profile/` và các thư mục tương tự (việc riêng tư không bao giờ được chuyển)
3. **Dọn dẹp**: gộp mục trùng lặp, tách tệp quá lớn, đánh dấu mâu thuẫn, chuyển các dòng cũ của nhật ký quyết định sang tệp theo tháng, gộp bản sao xung đột đồng bộ và hợp nhất sổ cái của từng thiết bị (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). Không xóa tệp, không bỏ dòng đã có; mâu thuẫn được ghi vào ghi chú xác nhận chứ không tự sửa
4. **Dựng lại** mục lục, `.agent/boot.md` và `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Điều kiện tiên quyết

- **Thư mục bộ nhớ tạo bằng one-memory** (cùng cấu trúc: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). Plugin này không tạo thư mục; hãy dùng "bắt đầu thiết lập" của one-memory để tạo
- Python 3.9 trở lên (chỉ dùng thư viện chuẩn; không cần cài thêm)
- Vị trí thư mục được đọc giống one-memory: `vault` trong `~/.work-agent/config.json`, hoặc biến môi trường `WORK_AGENT_VAULT`

## Cài đặt (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Sau đó yêu cầu "`dreaming の手順で夜間の整理をして`" để chạy một lần. Plugin cũng kèm manifest cho Codex, Cursor và Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`), nhưng việc kiểm tra chủ yếu thực hiện trên Claude Code.

## Chạy mỗi đêm

Plugin không có đồng hồ. Hãy đăng ký câu yêu cầu "`dreaming の手順で夜間の整理をして`" vào tác vụ định kỳ của ứng dụng máy tính, mỗi ngày lúc 3:00 (mặc định). **Chỉ đặt lịch ban đêm trên một máy** (nhiều máy cùng dọn một lúc sẽ gây xung đột đồng bộ). Cách tạo, quyền và cách kiểm tra xem tại [docs/scheduling.md](docs/scheduling.md) (tiếng Nhật).

## Quan hệ với one-memory (lồng nhau)

**one-memory đã kèm sẵn kỹ năng `dreaming` và các script của plugin này** (one-memory = memory-dreaming + phần còn lại), nên người dùng one-memory không cần cài plugin này. Ai chỉ cần dọn dẹp ban đêm thì cài riêng plugin này. **Chỉ cài một trong hai**: cài cả hai sẽ có hai kỹ năng `dreaming` trùng tên (khi đó hãy gỡ memory-dreaming). Cũng đừng tạo hai lịch chạy ban đêm. Ở lớp ngoài hơn nữa, **personal-work-agent kèm sẵn one-memory** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, lồng ba lớp). Chỉ cài một trong ba.

![Quan hệ lồng nhau: personal-work-agent chứa one-memory, one-memory chứa memory-dreaming (kỹ năng dreaming và các script dùng chung). Kho bên trong là bản gốc và được đồng bộ ra ngoài bằng sync_dreaming.py và sync_one_memory.py. Chỉ cài một trong ba](docs/images/nested.svg)

**Kho này là bản gốc.** Quy trình dreaming và các script ở đây được sửa tại đây. Để chép sang one-memory, chạy `python tools/sync_dreaming.py --from <đường dẫn của kho này>` trong bản checkout của one-memory (không sửa trực tiếp bản đã kèm trong one-memory). Tính năng mà plugin bên ngoài muốn thêm không được đưa vào script dùng chung ở đây, mà thêm qua một tập nhỏ cố định các điểm mở rộng (`scripts/memory_extension.py`; giao ước nằm ở [docs/extension.md](docs/extension.md)).

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `skills/dreaming/SKILL.md` | Quy trình dọn dẹp ban đêm |
| `skills/dreaming/references/` | Hướng dẫn đọc/ghi (`memory-conventions`) và định dạng mục lục (`memory-index`). Nội dung giống one-memory |
| `scripts/` | Công cụ mà quy trình gọi (chỉ thư viện chuẩn). Bản gốc nằm ở đây (được kèm vào one-memory) |
| `templates/`・`examples/sample-vault/` | Mẫu tối thiểu và ví dụ mà bài kiểm thử dùng (một thư mục bộ nhớ hư cấu) |
| `docs/scheduling.md` | Thiết lập chạy định kỳ |

## Phát triển

```
python -X utf8 -m unittest discover -s tests -v
```

Bản gốc của `skills/dreaming/` và `scripts/` là kho này. Hãy sửa ở đây, rồi chạy `tools/sync_dreaming.py` trong one-memory để cập nhật bản đã kèm.

## Giấy phép

MIT ([LICENSE](LICENSE))
