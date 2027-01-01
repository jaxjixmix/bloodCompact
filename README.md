BloodZip: Premium File Compression for macOS

A high-performance archive manager with native macOS integration, world-class compression 
ratios, and blazing-fast speeds that outperforms WinZip, RAR, and 7-Zip.

## Features

### Core Compression
- ⚡ Optimized DEFLATE (ZIP) algorithm with parallel compression
- 🔥 LZMA2 compression for maximum ratio (7z-compatible)
- 🎯 Adaptive compression selection (speed vs ratio)
- 📊 Real-time compression statistics

### User Interface
- 🎨 Native macOS Cocoa UI with system integration
- 🖱️ Drag-and-drop archive creation and extraction
- 📁 Finder context menu integration ("Create Archive", "Extract Here")
- 🔍 Archive browser with file preview
- 📈 Live progress with speed and time estimates

### CLI Power User
- ⚙️ Full-featured command-line interface
- 🔄 Batch operations and scripting
- 📦 Volume splitting for email/storage
- 🔐 AES-256 encryption support

### Advanced Features
- 🔒 Password protection with encryption
- 🛠️ Archive repair and recovery
- ✅ Integrity verification
- 📝 Archive comments and metadata
- 🎭 Solid archive support for better compression

## Quick Start

### GUI
```
bloodzip archive.zip /path/to/files
```

### CLI
```
# Compress with maximum ratio
bloodzip --compress --lzma2 ~/Documents ~/backup.7z

# Extract with progress
bloodzip --extract archive.zip --output ~/extract

# Create split volumes for email
bloodzip --split 25mb ~/large.zip ~/large*.zip

# Encrypt with password
bloodzip --compress --encrypt ~/private ~/private.zip
```

## Measured Performance (Apple M2, 8 cores)

Real numbers from `benchmarks/bench.py` on 30 MB text + 30 MB binary corpora
(full tables and methodology in `benchmarks/RESULTS.md`):

| Engine | Compress | Decompress | Ratio (text / bin) |
|---|---:|---:|---|
| ZIP -6 (zlib baseline) | 49 / 32 MB/s | 181 / 154 MB/s | 20.6% / 35.4% |
| **libdeflate -6, 1 core** | **139 / 121 MB/s** | **1092 / 680 MB/s** | 20.6% / 34.9% |
| **libdeflate -6, 8-core blocks** | **250 / 165 MB/s** | — | 20.6% / 35.3% |
| Fast mode (level 1, 8 cores) | 644 / 437 MB/s | — | 25.8% / 39.0% |
| zstd -3 (native format) | 460 / 475 MB/s | 885 / 759 MB/s | 20.4% / 32.9% |
| LZMA2 / xz -6 (max ratio) | 5 / 7 MB/s | — | 14.5% / 23.5% |
| 7-Zip 26.07 zip -mx6 | 12 / 15 MB/s | 294 / 203 MB/s | 19.8% / 34.3% |

## Technical Stack
- Language: Blood (safe, fast, compiled)
- UI Framework: Tauri + React (cross-platform: macOS, Windows, Linux)
- Compression: libdeflate (DEFLATE), liblzma (LZMA2), libzstd (zstd)
- Encryption: OpenSSL (AES-256-CBC)
