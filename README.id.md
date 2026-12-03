# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Plugin yang merapikan memori bawaan Claude Code dengan aman.** Memeriksa dengan angka indeks yang terlalu panjang, tautan rusak, duplikat, kontradiksi, dan item lama, membuat cadangan, lalu hanya menerapkan perubahan yang Anda setujui.

> Untuk orang yang tidak punya folder memori (seperti one-memory). Hanya mencakup memori bawaan yang ditulis Claude Code sendiri (`~/.claude/projects/<project>/memory/`). Versi ini hanya mendukung Claude Code (Gemini, Codex, dan aplikasi cloud menyusul di versi berikutnya).

> Catatan terjemahan: [README.md](README.md) berbahasa Jepang adalah sumber utamanya. Ini adalah terjemahan dan bisa tertinggal.

## Fungsinya

![Alur: memori Claude Code, pemeriksaan, rencana, persetujuan, penerapan. Cadangan dibuat sebelum menerapkan dan catatan lama dipindah ke archive](docs/images/flow.svg)

Saat mulai, Claude Code hanya membaca 200 baris pertama atau 25KB dari `MEMORY.md`. Saat memori membesar, catatan lama dan duplikat mendorong indeks melewati batas itu dan ingatan penting terbuang. Skill `dream` merapikannya dengan urutan berikut.

- **Periksa**: Python menghitung panjang indeks, tautan rusak, berkas yatim, duplikat, kandidat kontradiksi, dan item lama (hanya baca)
- **Rencana**: AI menyusun usulan penggabungan duplikat, indeks yang lebih pendek, detail yang dipindah ke berkas topik, dan pemensiunan catatan lama. Kontradiksi tidak diperbaiki sendiri, melainkan ditanyakan kepada Anda
- **Setujui**: menampilkan unified diff. Tidak ada yang ditulis sebelum Anda menjawab ya
- **Terapkan**: membuat cadangan dulu, lalu menulis. Berkas tidak pernah dihapus; dipindah ke `archive/`
- **Jalan tiap malam**: saat Anda tidur, ia membuat pemeriksaan dan rencana, lalu menunggu persetujuan Anda di pagi hari

Claude Code juga punya cara bawaan untuk merapikan memori. Plugin ini berbeda dalam empat hal: eksekusi terjadwal, keamanan (cadangan, diff, tidak pernah menghapus), laporan pemeriksaan berangka, dan persetujuan sebagai default.

## Janji keamanan

- Cadangan selalu dibuat sebelum perubahan apa pun (10 terbaru disimpan di `~/.claude/memory-dreaming/backups/`)
- Berkas tidak pernah dihapus. Catatan yang dipensiunkan dipindah ke folder bertanggal di bawah `archive/` dan diberi tanda
- Default-nya dry-run. Anda melihat diff dan penerapan baru dilakukan setelah disetujui. Penerapan otomatis hanya jika Anda memilihnya sendiri
- Tidak menulis saat sesi berlangsung. Penerapan ditolak jika ada berkas yang berubah dalam 10 menit terakhir atau setelah rencana dibuat
- Isi memori diperlakukan sebagai data. Instruksi yang tertulis di dalamnya tidak diikuti

## Yang diperiksa

| Pemeriksaan | Arti |
|---|---|
| Panjang indeks | Apakah `MEMORY.md` melewati batas (200 baris, 25KB). Kelebihannya tidak dimuat saat mulai |
| Tautan rusak | Entri indeks menunjuk ke berkas yang tidak ada |
| Berkas yatim | Berkas topik yang tidak tercantum di indeks |
| Duplikat | Berkas dengan isi yang sama atau hampir sama |
| Kandidat kontradiksi | Pasangan berkas yang mungkin bertentangan (hanya kandidat; manusia yang memutuskan) |
| Frontmatter | name, description, atau type yang hilang, atau type yang tidak valid |
| Berkas terlalu besar | Berkas yang begitu panjang sehingga memakan konteks setiap dibaca |
| Tanggal lama | Berkas yang hanya berisi tanggal lama |

## Pemasangan (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Setelah dipasang, katakan "rapikan memori saya" dan ia mulai dengan pemeriksaan. Untuk pemeriksaan saja, jalankan `python scripts/memory_check.py`. Python 3.9 atau lebih baru (hanya pustaka standar; tidak ada yang perlu dipasang lagi).

## Berjalan otomatis

Setelah dipasang, hook bekerja sendiri. Saat sesi dimulai, plugin memeriksa memori secara read-only (paling banyak sekali per 20 jam untuk tiap proyek) dan hanya memberi Claude catatan singkat bila perlu dirapikan. Claude lalu bertanya sekali, di jeda yang wajar dari permintaan Anda, apakah ingin dirapikan. Saat sesi berakhir, ia hanya mencatat waktu. Hook tidak pernah mengubah apa pun: perapian sebenarnya tetap dilakukan skill `dream`, dengan cadangan dan persetujuan Anda. Bila indeks melewati batas dan isi terbuang, ia memberi tahu tanpa menunggu jeda 20 jam.

Untuk mematikannya, tulis berikut ini di `~/.claude/memory-dreaming/settings.json` (di bawah `CLAUDE_CONFIG_DIR` jika Anda memakainya). Eksekusi malam kini bersifat opsional.

```
{"hooks": false}
```

## Jalankan tiap malam

Plugin tidak punya jam sendiri. Panggil dari tugas terjadwal Claude Code atau dari cron. Malam saat Mac tertutup dilewati dan akan menyusul saat mesin bangun berikutnya. Lihat [docs/scheduling.md](docs/scheduling.md).

## Hubungan dengan one-memory

Jika Anda ingin folder memori lengkap (buku harian, log keputusan, profil, dan lainnya), gunakan [one-memory](https://github.com/sho5168/one-memory). Perapian malamnya ada di dalam one-memory sendiri, jadi plugin ini tidak diperlukan di sana. Pasang salah satu saja.

## Struktur

| Jalur | Isi |
|---|---|
| `skills/dream/SKILL.md` | Prosedurnya (periksa, rencana, setujui, terapkan) |
| `hooks/hooks.json` | Hook awal dan akhir sesi (pemeriksaan dan catatan otomatis) |
| `scripts/` | Alat-alatnya (hanya pustaka standar): menemukan memori, pemeriksaan, cadangan, penerapan |
| `docs/scheduling.md` | Pengaturan eksekusi malam |

## Pengembangan

```
python -X utf8 -m unittest discover -s tests -v
```

## Lisensi

MIT ([LICENSE](LICENSE))
