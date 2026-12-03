# Memory Dreaming

[![tests](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml/badge.svg)](https://github.com/sho5168/memory-dreaming/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

[日本語](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Português (Brasil)](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Tiếng Việt](README.vi.md) | [Bahasa Indonesia](README.id.md) | [हिन्दी](README.hi.md)

**Plugin yang merapikan folder memori buatan one-memory pada malam hari.** Plugin ini melengkapi entri buku harian yang lupa ditulis, memindahkan hal yang dipelajari ke folder memori, memeriksa duplikat, file yang terlalu besar, dan kontradiksi, lalu membangun ulang daftar isi dan indeks (perapian malam = "dreaming").

> Skill `dreaming` yang dipisahkan dari [one-memory](https://github.com/sho5168/one-memory) agar bisa dipasang sendiri. Tidak ada pembacaan/penulisan memori saat percakapan, pengaturan awal, maupun hook. Ini komponen yang **hanya mengurus perapian malam**. (Panduannya sendiri ditulis dalam bahasa Jepang.)

> Catatan terjemahan: [README.md](README.md) berbahasa Jepang adalah versi sumber. Teks ini adalah terjemahannya dan mungkin sedikit tertinggal.

## Apa yang dilakukan

![Alur perapian malam: melengkapi buku harian, memindahkan hal yang dipelajari, membersihkan, menulis catatan tinjauan, membangun ulang indeks dan boot.md, melapor](docs/images/nightly-pass.svg)

Mengikuti `skills/dreaming/SKILL.md`, agen melakukan hal berikut:

1. **Melengkapi**: mencari percakapan yang belum ada di bagian "Log" buku harian dari log percakapan lokal dan menambahkannya (`scripts/diary_backfill.py`; hanya Claude Code; isi percakapan lengkap tidak disimpan)
2. **Memindahkan hal yang dipelajari**: dari log buku harian ke `profile/` dan folder sejenis (urusan pribadi tidak pernah dipindahkan)
3. **Membersihkan**: menggabungkan duplikat, memecah file yang terlalu besar, menandai kontradiksi, memindahkan baris lama log keputusan ke file bulanan, menggabungkan salinan konflik sinkronisasi, dan menyatukan buku besar tiap perangkat (`vault_check.py`, `decisions_rollover.py`, `conflict_merge.py`, `ledger_fold.py`). Tidak menghapus file dan tidak membuang baris yang ada; kontradiksi ditulis di catatan tinjauan, tidak diperbaiki
4. **Membangun ulang** daftar isi, `.agent/boot.md`, dan `.agent/build/` (`memory_boot.py`, `memory_compile.py`)

## Prasyarat

- **Folder memori yang dibuat dengan one-memory** (struktur sama: `settings.md`, `decisions.md`, `diary/`, `review-notes.md`, ...). Plugin ini tidak membuat folder; gunakan "mulai pengaturan" di one-memory untuk itu
- Python 3.9 atau lebih baru (hanya pustaka standar; tidak perlu memasang apa pun)
- Lokasi folder dibaca seperti di one-memory: `vault` di `~/.work-agent/config.json`, atau variabel lingkungan `WORK_AGENT_VAULT`

## Instalasi (Claude Code)

```
/plugin marketplace add sho5168/memory-dreaming
/plugin install memory-dreaming@memory-dreaming
```

Setelah itu, minta "`dreaming の手順で夜間の整理をして`" untuk menjalankannya sekali. Manifes untuk Codex, Cursor, dan Antigravity (`.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `.agents/plugins/`) juga disertakan, tetapi pengujian terutama dilakukan di Claude Code.

## Jalankan setiap malam

Plugin tidak punya jam. Daftarkan teks permintaan "`dreaming の手順で夜間の整理をして`" ke tugas terjadwal aplikasi desktop, setiap hari pukul 3:00 (bawaan). **Jadwalkan eksekusi malam hanya di satu komputer** (merapikan dari beberapa komputer sekaligus menimbulkan konflik sinkronisasi). Cara membuat, izin, dan cara memeriksa ada di [docs/scheduling.md](docs/scheduling.md) (bahasa Jepang).

## Hubungan dengan one-memory (bersarang)

**one-memory menyertakan skill `dreaming` dan skrip plugin ini** (one-memory = memory-dreaming + bagian lainnya), jadi pengguna one-memory tidak perlu memasang plugin ini. Orang yang hanya butuh perapian malam memasang plugin ini sendiri. **Pasang hanya salah satu**: jika keduanya dipasang, ada dua skill `dreaming` dengan nama sama (jika begitu, copot memory-dreaming). Jangan juga membuat dua jadwal malam. Satu tingkat lebih luar, **personal-work-agent menyertakan one-memory** (personal-work-agent ⊃ one-memory ⊃ memory-dreaming, tiga tingkat). Pasang hanya salah satu dari ketiganya.

![Hubungan bersarang: personal-work-agent berisi one-memory, yang berisi memory-dreaming (skill dreaming dan skrip bersama). Repositori bagian dalam adalah sumber utama dan disalin ke luar dengan sync_dreaming.py dan sync_one_memory.py. Pasang hanya salah satu dari ketiganya](docs/images/nested.svg)

**Repositori ini adalah sumber utama.** Prosedur dreaming dan skrip di sini diperbaiki di sini. Untuk menyalinnya ke one-memory, jalankan `python tools/sync_dreaming.py --from <path repositori ini>` di checkout one-memory (jangan mengubah langsung salinan di dalam one-memory). Fitur yang ingin ditambahkan plugin luar tidak dimasukkan ke skrip bersama di sini, melainkan lewat sekumpulan kecil titik ekstensi yang tetap (`scripts/memory_extension.py`; kontraknya ada di [docs/extension.md](docs/extension.md)).

## Struktur

| Path | Isi |
|---|---|
| `skills/dreaming/SKILL.md` | Prosedur perapian malam |
| `skills/dreaming/references/` | Panduan baca/tulis (`memory-conventions`) dan format daftar isi (`memory-index`). Isinya sama dengan di one-memory |
| `scripts/` | Alat yang dipanggil prosedur (hanya pustaka standar). Sumber utamanya di sini (disertakan ke one-memory) |
| `templates/`・`examples/sample-vault/` | Templat minimal dan contoh yang dipakai pengujian (folder memori fiktif) |
| `docs/scheduling.md` | Pengaturan eksekusi terjadwal |

## Pengembangan

```
python -X utf8 -m unittest discover -s tests -v
```

Sumber utama `skills/dreaming/` dan `scripts/` adalah repositori ini. Perbaiki di sini, lalu jalankan `tools/sync_dreaming.py` di one-memory untuk memperbarui salinan yang disertakan.

## Lisensi

MIT ([LICENSE](LICENSE))
