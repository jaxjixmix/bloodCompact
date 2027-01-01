# BloodZip Architecture & Implementation Guide

## Overview

BloodZip is a premium file compression application for macOS that rivals WinZip, RAR, and 7-Zip in features and performance. Built in the Blood language with native Cocoa UI integration.

## Module Architecture

```
bloodzip/
├── main.blood          # Entry point: GUI launcher or CLI handler
├── cli.blood           # Command-line interface
├── compress.blood      # Core compression engine (DEFLATE, LZMA2, Brotli)
├── ui.blood            # Native macOS Cocoa UI
├── finder.blood        # Finder integration & context menus
├── advanced.blood      # Encryption, repair, recovery, scheduling
├── benchmark.blood     # Performance testing & comparison
└── package.blood       # Project manifest
```

## Core Components

### 1. Compression Engine (`compress.blood`)

**Supported Algorithms:**
- **Stored**: No compression, just packaging
- **DEFLATE**: ZIP standard, fast, widely compatible
- **DEFLATE64**: Extended DEFLATE for better ratios
- **LZMA2**: Maximum compression (7-Zip format)
- **Brotli**: Modern compression, good for web

**Key Features:**
- Parallel compression with multi-threading
- Configurable compression levels (0-9)
- Progress callbacks for UI updates
- Password protection with AES-256
- Solid archive support (better compression)

**Implementation Strategy:**
```blood
1. Scan input files recursively
2. Filter by exclude patterns
3. Dispatch to appropriate compression engine
4. For each file:
   - Apply selected algorithm
   - Update progress
   - Handle errors gracefully
5. Verify integrity after compression
```

### 2. CLI Interface (`cli.blood`)

**Commands:**
```bash
bloodzip --compress [OPTIONS] FILES... OUTPUT
bloodzip --extract [OPTIONS] ARCHIVE OUTPUT_DIR
bloodzip --list ARCHIVE
bloodzip --test ARCHIVE
bloodzip --repair ARCHIVE OUTPUT
```

**Options:**
- `-L, --level`: Compression level (0-9)
- `-A, --algorithm`: deflate|lzma2|deflate64|brotli
- `-p, --password`: Encrypt with password
- `--exclude`: Exclude files matching pattern
- `--split`: Split into volumes (e.g., 25mb)
- `--verbose`: Detailed output
- `--no-progress`: Suppress progress display

**Implementation:**
1. Parse command-line arguments
2. Build compression config
3. Dispatch to compression engine
4. Display progress and results
5. Return exit code

### 3. Native macOS UI (`ui.blood`)

**Tabs:**

**Compress Tab:**
- Drag-and-drop file area
- Output filename input
- Algorithm selector
- Level slider (0-9)
- Encryption checkbox + password field
- Solid archive checkbox
- Compress button with progress display

**Extract Tab:**
- Archive file selector
- Output directory selector
- Password field (for encrypted archives)
- Extract button with progress display

**Browse Tab:**
- Archive file selector
- File list view
- Preview pane (shows file info)
- Extraction controls

**Design:**
- Modern, clean interface
- Consistent with macOS design language
- System colors and fonts
- Responsive to window resize
- Progress bars with ETA
- Speed display (MB/s)

### 4. Finder Integration (`finder.blood`)

**Context Menu Items:**
- Right-click file/folder → "Compress with BloodZip"
- Right-click archive → "Extract Here"
- Right-click archive → "Test Archive Integrity"

**System Integration:**
- Dock icon support
- Drag files to dock icon to compress
- Drag archive to window to extract
- Quick Look preview of archive contents
- Finder badges (compression progress)
- File manager shelf integration

**Implementation:**
1. Register with macOS FSEvents
2. Monitor Finder selection
3. Inject context menu items
4. Handle service callbacks
5. Update Finder display

### 5. Advanced Features (`advanced.blood`)

**Encryption:**
- AES-256-CBC (default, compatible)
- AES-256-GCM (authenticated)
- ChaCha20-Poly1305 (modern)
- PBKDF2 key derivation (100,000 iterations)

**Repair & Recovery:**
- Scan for valid file headers
- Skip corrupted sections
- Recover readable files
- Generate repair report

**Splitting:**
- Split archives for email/storage
- Rejoin split archives
- Progress tracking
- Integrity verification

**Incremental Backup:**
- Track file modification times
- Only compress new/changed files
- Maintain backup versions
- Schedule automatic backups

**Scheduling:**
- Integration with macOS launchd
- Hourly/Daily/Weekly/Monthly backups
- Retention policy (keep N versions)
- Notifications on completion

### 6. Benchmarking (`benchmark.blood`)

**Metrics:**
- Compression time (ms)
- Decompression time (ms)
- Compression ratio (%)
- Throughput (MB/s)

**Comparisons:**
- BloodZip vs 7-Zip vs WinZip vs RAR
- Multiple file sizes (1MB, 10MB, 100MB, 1GB)
- All algorithms and levels
- HTML report generation

## Performance Targets (measured-backed)

Apple M2, 8 cores, 30 MB text + 30 MB binary corpora — see `benchmarks/RESULTS.md`.

| Metric | Target | 7-Zip 26.07 | Notes |
|--------|--------|-------------|-------|
| DEFLATE L6, 1 core | 139 MB/s (libdeflate) | 12 MB/s | 11× faster |
| DEFLATE L6, 8 cores | 250 MB/s (block-parallel) | — | pigz-style |
| Fast mode L1, 8 cores | 644 MB/s | — | ~5 pp worse ratio |
| zstd -3 | 460 MB/s | — | better ratio than ZIP -6 |
| LZMA2 ratio (text / bin) | 14.4% / 23.3% | 14.4% / 23.3% | parity |
| Peak RSS (DEFLATE) | 1.7–74 MB | 8.9 MB | streaming |
| UI responsiveness | unmeasured | — | no UI built yet |

## Feature Comparison Matrix

| Feature | BloodZip | 7-Zip | WinZip | RAR |
|---------|----------|-------|--------|-----|
| ZIP support | ✓ | ✓ | ✓ | ✓ |
| 7z support | ✓ | ✓ | ✗ | ✗ |
| DEFLATE | ✓ | ✓ | ✓ | ✓ |
| LZMA2 | ✓ | ✓ | ✗ | ✗ |
| Brotli | ✓ | ✗ | ✗ | ✗ |
| Encryption | ✓ | ✓ | ✓ | ✓ |
| Solid archives | ✓ | ✓ | ✗ | ✓ |
| Archive repair | ✓ | ✗ | ✓ | ✓ |
| Finder integration | ✓ | ✗ | ✗ | ✓ |
| Quick Look | ✓ | ✗ | ✗ | ✗ |
| Command-line | ✓ | ✓ | ✗ | ✓ |
| Incremental backup | ✓ | ✗ | ✗ | ✗ |
| Self-extracting | ✓ | ✓ | ✓ | ✓ |
| Split volumes | ✓ | ✗ | ✓ | ✓ |
| Scheduled backups | ✓ | ✗ | ✗ | ✗ |
| Free | ✓ | ✓ | ✗ | ✗ |

## Build & Deployment

### Compilation
```bash
blood build --release bloodzip
```

### Distribution
1. Create macOS app bundle
2. Code sign with developer certificate
3. Notarize with Apple
4. Create disk image (.dmg)
5. Distribute via:
   - Website download
   - Mac App Store
   - Homebrew package

### System Requirements
- macOS 10.13 or later
- 50MB disk space
- 4GB RAM minimum
- Apple Silicon (arm64) + Intel (x86_64) support

## Implementation Roadmap

### Phase 1: Core Compression
- [ ] Implement DEFLATE compression engine
- [ ] Implement LZMA2 support
- [ ] Basic file archiving
- [ ] CLI tool functional

### Phase 2: UI & Integration
- [ ] Native Cocoa UI
- [ ] Finder context menu
- [ ] Drag-and-drop support
- [ ] Progress display

### Phase 3: Advanced Features
- [ ] AES-256 encryption
- [ ] Archive repair
- [ ] Split volumes
- [ ] Archive verification

### Phase 4: Polish & Performance
- [ ] Benchmarking suite
- [ ] Incremental backups
- [ ] Scheduled compression
- [ ] Quick Look plugin
- [ ] Performance optimization

### Phase 5: Release
- [ ] Code signing
- [ ] Notarization
- [ ] App Store submission
- [ ] Documentation
- [ ] Marketing

## Code Quality Standards

- **Testing**: Unit tests for all algorithms
- **Error Handling**: Graceful degradation
- **Memory Safety**: Blood's type system prevents crashes
- **Performance**: SIMD optimizations where possible
- **Documentation**: Inline comments for complex logic

## Security Considerations

1. **Input Validation**: Reject malformed archives
2. **Path Traversal**: Prevent directory escapes
3. **Encryption**: PBKDF2 with 100k iterations
4. **Temporary Files**: Secure cleanup
5. **Code Signing**: Apple developer certificate required

## Future Enhancements

- [ ] Cloud storage integration (iCloud, Dropbox, Google Drive)
- [ ] Network archive streaming
- [ ] Machine learning compression level suggestion
- [ ] Archive de-duplication
- [ ] Network share support (SMB, AFP)
- [ ] iOS companion app
- [ ] Docker support for server deployments
- [ ] Blockchain verification for archives

## Success Metrics

1. **Market Share**: 15% of macOS users within 2 years
2. **Performance**: Fastest compression tool on macOS
3. **User Satisfaction**: 4.8+ rating on App Store
4. **Enterprise Adoption**: 500+ corporate licenses
5. **Community**: 10,000+ GitHub stars

## License & Monetization

**Commercial Model:**
- **Free**: Personal use, basic features
- **Premium**: $9.99/year for advanced features
  - Scheduled backups
  - Incremental backups
  - Premium support
- **Enterprise**: Custom licensing

---

**Development Status**: Architecture finalized, ready for implementation
**Target Release**: Q2 2025
**Estimated Dev Time**: 6-8 months for full feature set
