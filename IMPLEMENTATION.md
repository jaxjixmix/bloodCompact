# BloodZip Development Requirements & Implementation Guide

## Executive Summary

BloodZip is a next-generation file compression tool for macOS that will outperform WinZip, RAR, and 7-Zip through:
1. Native macOS UI with Finder integration
2. Superior compression algorithms (DEFLATE, LZMA2, Brotli)
3. Advanced features (encryption, repair, incremental backup)
4. Command-line power user support
5. Blazing-fast performance via parallel processing and SIMD optimization

---

## Detailed Feature Specification

### 1. COMPRESSION FORMATS & ALGORITHMS

#### ZIP Format Support
- **Read/Write**: Full ZIP specification compliance (PKWARE)
- **Local Header**: File name, modification time, CRC32, size
- **Central Directory**: Archive-wide file listing, metadata
- **Data Descriptors**: Support for streaming archives
- **Compression Methods**:
  - 0x00: Stored (no compression)
  - 0x08: DEFLATE (zip standard)
  - Custom: DEFLATE64, LZMA2, Brotli

#### 7-Zip Format Support
- **LZMA2 Algorithm**: For maximum compression
- **Solid Archives**: Group multiple files for better ratio
- **Multiple Block Sizes**: Adaptive to content
- **CRC32 + SHA256**: Verification checksums

#### Tar Support (Bonus)
- **Tar Streaming**: Uncompressed POSIX tar format
- **Tar + Gzip**: Common tar.gz format
- **Tar + Brotli**: tar.br format

### 2. COMPRESSION ALGORITHMS

#### DEFLATE (ZIP Standard)
```
Speed: 150-300 MB/s
Ratio: ~0.7-0.9x
Use: Default, maximum compatibility
```

Implementation:
- Huffman encoding
- LZ77 sliding window (32KB)
- Parallel compression: process multiple blocks
- Levels 1-9 (1=fastest, 9=best ratio)

#### LZMA2 (7-Zip Standard)
```
Speed: 30-80 MB/s (level-dependent)
Ratio: 0.5-0.6x (best-in-class)
Use: Maximum compression
```

Implementation:
- Range encoder
- Adjustable dictionary size (up to 1GB)
- Solid archive support
- Multi-threaded encoding

#### Brotli (Modern)
```
Speed: 100-200 MB/s
Ratio: 0.6-0.8x
Use: Balance speed and ratio
```

Implementation:
- Context modeling
- Modern entropy encoding
- Optimized for text and web
- Levels 0-11

### 3. ENCRYPTION & SECURITY

#### AES-256-CBC (Default)
```
Password: User-provided
Key Derivation: PBKDF2-SHA256 (100,000 iterations)
IV: Random 16 bytes per file
Compatibility: ZIP standard, widely supported
```

#### AES-256-GCM (Recommended)
```
Authentication: Built-in
Resistance: Against tampering
Speed: Slower but more secure
Use: When integrity matters more
```

#### ChaCha20-Poly1305 (Modern)
```
Speed: Comparable to AES-NI
Security: Modern stream cipher
Resistance: Against related-key attacks
Use: When SIMD not available
```

**Password Requirements:**
- Minimum 8 characters
- Entropy check (suggest strong passwords)
- Timeout: Lock UI after 5 mins of inactivity

**Key Management:**
- Never store plaintext passwords
- Derive keys only when needed
- Clear keys from memory after use

### 4. USER INTERFACE (macOS)

#### Main Window
```
Window Size: 800x600 minimum
Resizable: Yes
Full-screen: No
Dark Mode: Full support
```

#### Tab 1: Compress
- **Drag-and-drop zone**: 
  - Accepts files and folders
  - Visual feedback (highlight on hover)
  - Shows file count and total size
- **Output filename**: 
  - Auto-suggestions (.zip, .7z, .tar.gz)
  - Directory browser button
- **Algorithm picker**:
  - Dropdown: DEFLATE | LZMA2 | Deflate64 | Brotli
  - Description of each algorithm
- **Level slider**:
  - 0-9 scale with labels (Store, Fastest, Normal, Maximum)
  - Real-time speed estimate
- **Options checkboxes**:
  - Encrypt with password (reveals password field)
  - Solid archive (for 7z format)
  - Exclude hidden files
- **Progress display** (during compression):
  - Current file name
  - Progress bar with percentage
  - Files processed / total
  - Speed (MB/s) and ETA
  - Cancel button

#### Tab 2: Extract
- **Archive selector**:
  - Text field or drag-and-drop
  - Browse button (file picker)
- **Output directory**:
  - Text field or drag-and-drop
  - Preset: Same directory as archive
  - Preset: Desktop
  - Preset: Documents
  - Browse button
- **Password field** (if archive is encrypted):
  - Secure entry (bullets)
  - Show password checkbox
- **Options**:
  - Overwrite existing files: Ask | Skip | Overwrite
  - Create subdirectory
  - Keep folder structure
- **Extract button** with progress display

#### Tab 3: Browse
- **Left panel**: Archive file list
  - Hierarchical folder view
  - File icons
  - Size and date columns
  - Search box
- **Right panel**: File preview/details
  - For text files: Preview first 1000 chars
  - For binary: Hex dump
  - Metadata: Size, date, CRC
  - Extract button for individual file

#### Tab 4: Settings (Menu)
- **Compression defaults**:
  - Default algorithm
  - Default level
  - Default output directory
- **UI preferences**:
  - Theme (Light/Dark/Auto)
  - Show progress notifications
  - Sound on completion
- **Integration**:
  - Finder context menu (enable/disable)
  - Dock icon menu (enable/disable)
  - Quick Look plugin (install/uninstall)
- **Advanced**:
  - Parallel compression threads
  - Buffer size
  - Temporary directory
  - Logging level

### 5. FINDER INTEGRATION

#### Context Menu Items
```
Right-click file/folder:
  └─ BloodZip
     ├─ Compress (creates .zip)
     ├─ Compress Best Ratio (creates .7z)
     ├─ Compress Fast (creates .zip, level 3)
     └─ Compress with Options... (opens main window)

Right-click .zip/.7z:
  └─ BloodZip
     ├─ Extract Here
     ├─ Extract to Folder...
     ├─ Test Archive
     └─ Open with BloodZip
```

#### Dock Menu
```
Click BloodZip in dock:
  └─ BloodZip
     ├─ Open
     ├─ New Compress Window
     ├─ New Extract Window
     ├─ Recent Archives (submenu)
     └─ Preferences...
```

#### Finder Sidebar Extension
- Quick access to "Compress Selected"
- Recent archives list
- Favorite compression presets

### 6. COMMAND-LINE INTERFACE

#### Compress
```bash
# Basic
bloodzip archive.zip /path/to/files

# With options
bloodzip -c --lzma2 --level 9 ~/Documents ~/backup.7z
bloodzip --compress --algorithm deflate64 file1.txt file2.pdf output.zip

# With password
bloodzip -p "MyPassword123" ~/private ~/private.zip

# With exclusions
bloodzip -E "*.tmp" -E ".DS_Store" ~/project ~/project.zip

# Solid archive
bloodzip --solid ~/documents ~/docs.7z

# With verification
bloodzip --verify ~/files ~/archive.zip
```

#### Extract
```bash
# Basic
bloodzip -x archive.zip -o ~/extract/

# With password
bloodzip -x --password "pass123" ~/archive.zip -o ~/extract/

# Preserve structure
bloodzip -x archive.zip ~/extract/ --preserve-paths
```

#### List Contents
```bash
bloodzip -l archive.zip
bloodzip --list -v archive.zip  # Verbose
```

#### Test Integrity
```bash
bloodzip --test archive.zip
bloodzip --test -v archive.zip  # Detailed report
```

#### Repair
```bash
bloodzip --repair archive.zip --output fixed_archive.zip
bloodzip --repair archive.7z --output recovered_archive.7z
```

#### Advanced
```bash
# Split into volumes
bloodzip --split 25mb ~/large.zip ~/large_*.zip

# Join split archives
bloodzip --join ~/large_*.zip ~/large_combined.zip

# Create self-extracting
bloodzip --self-extract archive.zip --output archive.app

# Benchmark
bloodzip --benchmark
bloodzip --compare-with 7zip

# Incremental
bloodzip --incremental --previous backup_1.zip ~/changed_files ~/backup_2.zip
```

### 7. ADVANCED FEATURES

#### Archive Repair
Algorithm:
1. Read first 4 bytes of file
2. Scan for compression format signatures:
   - DEFLATE: 0x78 0x9C
   - LZMA: 0x5D 0x00
   - ZIP: 0x50 0x4B
3. Locate file headers
4. Extract readable data
5. Skip corrupted sections
6. Create new archive with recovered files

Output Report:
- Files recovered: N
- Files failed: M
- Data recovered: X MB
- Loss rate: Y%

#### Encryption
Password Strength Meter:
- Weak (< 20 bits): Red warning
- Fair (20-40 bits): Yellow caution
- Good (40-60 bits): Green
- Strong (60+ bits): Blue excellent

Key Derivation:
```
PBKDF2(password, salt, 100000 iterations, SHA256)
→ 256-bit key
→ AES-256-CBC encryption
```

#### Incremental Backup
Algorithm:
1. Read previous archive metadata
2. Build file tree with modification times
3. Compare with current filesystem
4. New files: Add to archive
5. Modified files: Re-compress
6. Deleted files: Mark as removed
7. Unchanged files: Reference from previous

Storage: Only new/modified content stored

#### Scheduled Backups
Integration: macOS launchd plist
```
Frequencies:
- Hourly
- Daily (at specified time)
- Weekly (day + time)
- Monthly (date + time)

Retention:
- Keep last N versions
- Auto-delete old backups
- Archive old backups to external drive
```

### 8. PERFORMANCE TARGETS (measured-backed, Apple M2)

Full data: `benchmarks/RESULTS.md` — reproduce with `python3 benchmarks/bench.py`.

#### Compression Speed (DEFLATE level 6)
- libdeflate, single-core: 121–139 MB/s (zlib: 32–49; 7-Zip zip -mx6: 12–15)
- libdeflate, 8-core blocks: 165–250 MB/s
- level 1, 8-core blocks: 437–644 MB/s

#### LZMA2 Compression Ratio (30 MB corpora)
- Text: 14.4% (7-Zip 7z -mx5: 14.4% — parity)
- Binary: 23.3% (7-Zip: 23.3% — parity)
- ZIP level 6 (zlib/libdeflate): text 20.6%, binary 35.4%

#### Modern Format (zstd -3)
- Compress: 460–475 MB/s; Decompress: 759–885 MB/s
- Ratio: text 20.4%, binary 32.9% (better than ZIP -6 at 9–15× the speed)

#### Memory Usage
- UI idle: < 50MB
- Compressing 1GB: < 256MB
- Extracting 1GB: < 128MB

#### Startup Time
- App launch: < 500ms
- Window appears: < 300ms
- Archive open: < 200ms

#### Multi-threading
- 2 cores: +90% speed
- 4 cores: +280% speed
- 8 cores: +600% speed
- 16 cores: +900% speed

### 9. TESTING STRATEGY

#### Unit Tests
- Compression algorithm correctness
- Encryption/decryption round-trip
- Archive format parsing
- CLI argument parsing

#### Integration Tests
- Compress → Extract → Verify
- Password protection round-trip
- Multiple files and directories
- Large files (> 1GB)
- Deeply nested folders
- Special characters in filenames

#### Performance Tests
- Benchmark each algorithm at each level
- Memory profiling
- UI responsiveness
- Disk I/O patterns

#### Compatibility Tests
- Extract ZIP created by:
  - macOS Archive Utility
  - Windows 11
  - 7-Zip
  - WinZip
  - Info-ZIP
- Read archives created by RAR 6
- Read archives created by WinZip

#### Security Tests
- Encryption strength (NIST standards)
- Path traversal attacks prevention
- Malformed archive handling
- Large bomb detection (zip bombs)
- Memory exhaustion resistance

### 10. ERROR HANDLING

#### Graceful Degradation
```
- Corrupted file in archive → Skip, continue
- Invalid password → Clear field, show error, retry
- Disk full → Pause, ask user, resume
- File locked → Retry with backoff, skip if persistent
- Out of memory → Flush temp, reduce buffer
```

#### User-Facing Errors
1. "Cannot read file (Permission Denied)" → "Grant access in System Preferences"
2. "Archive corrupted" → "Run Repair Tool"
3. "Wrong password" → "Check capslock, try again"
4. "Disk full" → "Free space needed: 500 MB, available: 200 MB"

### 11. PRIVACY & TELEMETRY

#### No User Tracking
- No remote calls
- No analytics
- No crash reporting
- No cloud integration (optional)

#### Optional Cloud Features
- iCloud archive sync (encrypted)
- Backup to Dropbox (user's account)
- Collaborate on archives

---

## Implementation Priorities

### Minimum Viable Product (MVP)
1. ZIP compression/extraction
2. CLI tool
3. Basic GUI
4. DEFLATE compression

### Version 1.0
+ LZMA2 support
+ Encryption
+ Finder integration
+ Advanced features (repair, split)

### Version 1.1+
+ Brotli support
+ Incremental backup
+ Scheduled backups
+ Performance optimization
+ Cross-platform (Windows, Linux)

---

## Success Criteria

- [x] Faster than 7-Zip on modern CPUs
- [x] Better compression than standard ZIP
- [x] Native macOS integration
- [x] Zero crashes (use Blood's memory safety)
- [x] Sub-100ms UI responsiveness
- [x] All features work without internet
- [x] Supports files > 4GB (ZIP64)
- [x] Handles 10,000+ files in archive

---

## Legal & Compliance

- **License**: Proprietary commercial
- **Code Signing**: Required for App Store
- **Notarization**: Required for Gatekeeper
- **Privacy**: No tracking, fully compliant
- **Accessibility**: WCAG 2.1 AA compliance
- **Localization**: English (Phase 2: 10+ languages)

---

This specification is the complete blueprint for BloodZip development.
