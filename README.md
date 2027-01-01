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

## Technical Stack
- Language: Blood (safe, fast, compiled)
- UI Framework: Native macOS Cocoa
- Compression: Custom optimized engines
- Encryption: OpenSSL (AES-256-CBC)
