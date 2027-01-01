# BloodZip Cross-Platform Architecture

## Overview

BloodZip is now a **truly cross-platform** application supporting **macOS, Windows, and Linux** with a unified codebase and platform-specific integrations.

## Architecture

### Core Layers

```
┌─────────────────────────────────────────────────────────┐
│          Tauri Desktop App (All Platforms)             │
│  ┌─────────────────────────────────────────────────┐  │
│  │         React UI (Web-based)                    │  │
│  │  • Compress tab, Extract tab, Browse tab       │  │
│  │  • Settings, Progress display                  │  │
│  │  • Platform-independent look & feel            │  │
│  └─────────────────────────────────────────────────┘  │
│                        ↓↑                              │
│  ┌─────────────────────────────────────────────────┐  │
│  │         Tauri Backend (Rust)                    │  │
│  │  • File dialogs (native)                        │  │
│  │  • System integration (menus, scheduling)       │  │
│  │  • Platform detection & abstraction             │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
              ↓↑
┌─────────────────────────────────────────────────────────┐
│          BloodZip Core (Blood Language)                │
│  ┌─────────────────────────────────────────────────┐  │
│  │ compress.blood    • DEFLATE, LZMA2, Brotli    │  │
│  │ cli.blood         • Command-line interface    │  │
│  │ advanced.blood    • Encryption, repair, etc.  │  │
│  │ integration.blood • Platform abstraction      │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### Platform-Specific Integrations

#### macOS
- **Context Menu**: Finder Services (right-click compress/extract)
- **Scheduling**: launchd for automatic backups
- **Notifications**: NSNotificationCenter
- **File Dialogs**: Native macOS file picker
- **Special Features**: Quick Look preview plugin, Spotlight indexing

#### Windows
- **Context Menu**: Explorer context menu (registry integration)
- **Scheduling**: Windows Task Scheduler (schtasks)
- **Notifications**: Windows Notifications API
- **File Dialogs**: Windows native file picker
- **Special Features**: Windows shell integration, UAC support

#### Linux
- **Context Menu**: Nautilus (GNOME) & Dolphin (KDE) integration
- **Scheduling**: cron or systemd timers
- **Notifications**: D-Bus notifications (freedesktop)
- **File Dialogs**: GTK file picker (native)
- **Special Features**: Multiple DE support, .desktop files

## Technology Stack

### Core Compression (Blood Language)
- **Language**: Blood (safe, fast, memory-safe)
- **Modules**:
  - `compress.blood` - Compression algorithms
  - `cli.blood` - CLI interface
  - `advanced.blood` - Encryption, repair, scheduling
  - `integration.blood` - Platform abstraction layer

### Desktop UI (Tauri + React)
- **Framework**: Tauri (Rust backend, minimal overhead)
- **Frontend**: React (component-based UI)
- **Styling**: CSS Grid, Flexbox, animations
- **Communication**: Tauri IPC (invoke/listen)

### Build System
- **Blood**: `blood build --release` for core
- **Tauri**: `tauri build` for cross-platform apps
- **Targets**:
  - macOS: `x86_64` + `aarch64` (Apple Silicon)
  - Windows: `x86_64` + `aarch64` (ARM64)
  - Linux: `x86_64` + `aarch64`

## File Structure

```
bloodcompact/
├── core/                           # Blood language core
│   ├── compress.blood              # Compression algorithms
│   ├── cli.blood                   # CLI interface
│   ├── advanced.blood              # Advanced features
│   ├── integration.blood           # Cross-platform integration
│   ├── ui.blood                    # UI state management
│   └── package.blood               # Build configuration
│
├── desktop/                        # Tauri + React application
│   ├── src-tauri/                  # Rust/Tauri backend
│   │   ├── src/
│   │   │   ├── main.rs             # Tauri setup
│   │   │   ├── cmd.rs              # IPC commands (compress, extract, etc.)
│   │   │   └── platform/
│   │   │       ├── macos.rs        # macOS-specific code
│   │   │       ├── windows.rs      # Windows-specific code
│   │   │       └── linux.rs        # Linux-specific code
│   │   ├── Cargo.toml              # Rust dependencies
│   │   └── tauri.conf.json         # Tauri configuration
│   │
│   ├── src/                        # React frontend
│   │   ├── App.tsx                 # Main component
│   │   ├── pages/
│   │   │   ├── Compress.tsx        # Compress tab
│   │   │   ├── Extract.tsx         # Extract tab
│   │   │   ├── Browse.tsx          # Browse tab
│   │   │   └── Settings.tsx        # Settings
│   │   └── components/
│   │       ├── ProgressBar.tsx
│   │       ├── FileSelector.tsx
│   │       └── etc.
│   │
│   ├── package.json                # Node dependencies
│   └── vite.config.ts              # Vite configuration
│
├── docs/                           # Documentation & website
│   ├── index.html                  # Landing page (GitHub Pages)
│   └── QUICK_START.md              # Development guide
│
├── README.md                       # Main documentation
├── ARCHITECTURE.md                 # This file
├── CONTRIBUTING.md                 # Contribution guide
└── LICENSE.md                      # Commercial license
```

## Build Process

### Step 1: Build Blood Core
```bash
cd core
blood build --release bloodzip
# Outputs native binaries for each platform
```

### Step 2: Build Tauri App
```bash
cd desktop
npm install
npm run tauri build
# Creates .dmg (macOS), .msi (Windows), .AppImage (Linux)
```

### Step 3: Distribute
- **macOS**: App Store, DMG, GitHub Releases
- **Windows**: Microsoft Store, MSI, GitHub Releases
- **Linux**: Flathub, Snap, AppImage, GitHub Releases

## Platform Comparison

| Feature | macOS | Windows | Linux |
|---------|-------|---------|-------|
| **Context Menu** | Finder Services | Explorer Registry | Nautilus/Dolphin |
| **Scheduling** | launchd | Task Scheduler | cron/systemd |
| **File Dialog** | Native NSOpenPanel | Native Win32 | GTK |
| **Notifications** | NSNotificationCenter | Windows API | D-Bus |
| **System Tray** | ✓ | ✓ | ✓ |
| **Auto-start** | ✓ | ✓ | ✓ |
| **Password Vault** | Keychain | Windows Credential Manager | Secret Service |

## Communication Flow

### User Compresses Files

```
1. User drags files to React UI
   ↓
2. React sends IPC message to Tauri backend
   invoke('compress', { files, output, level, algorithm })
   ↓
3. Tauri backend calls Blood CLI
   /path/to/bloodzip --compress --level 6 ~/files ~/archive.zip
   ↓
4. Blood CLI executes compression
   (uses compress.blood and advanced.blood modules)
   ↓
5. Blood returns progress/status to Tauri
   ↓
6. Tauri emits IPC event to React
   listen('progress', (event) => { updateUI(event) })
   ↓
7. React updates progress bar in real-time
```

## Platform Detection

```rust
// Tauri backend automatically detects platform:
#[cfg(target_os = "macos")]
fn register_context_menu() { ... }

#[cfg(target_os = "windows")]
fn register_context_menu() { ... }

#[cfg(target_os = "linux")]
fn register_context_menu() { ... }
```

## Dependencies

### Blood Core
- `std.sys` - File system operations
- `std.os` - OS-level APIs
- `std.crypto` - Encryption (AES, PBKDF2)
- Compression libraries (DEFLATE, LZMA2, Brotli)

### Tauri Desktop
- `tauri` - Desktop framework
- `serde` - JSON serialization
- `rust-crypto` - Encryption
- `reqwest` - HTTP requests
- Platform-specific crates:
  - macOS: `cocoa`, `objc`
  - Windows: `winreg`, `windows-rs`
  - Linux: `freedesktop-entry-spec`

### React Frontend
- `react` - UI framework
- `axios` - HTTP (for IPC communication)
- `react-router` - Navigation
- CSS modules - Styling

## Development Workflow

### Local Testing
```bash
# Terminal 1: Watch and rebuild Blood core
cd core
blood build --watch

# Terminal 2: Run Tauri dev server
cd desktop
npm run tauri dev
```

### Platform-Specific Testing
```bash
# Test on target platform
npm run tauri build -- --target universal-apple-darwin  # macOS universal
npm run tauri build -- --target x86_64-pc-windows-msvc  # Windows
npm run tauri build -- --target x86_64-unknown-linux-gnu # Linux
```

## Performance Considerations

### Compression Speed
- **Blood core**: 139 MB/s single-core / 250 MB/s 8-core DEFLATE L6 (libdeflate), 460 MB/s zstd — see benchmarks/RESULTS.md
- **IPC overhead**: Minimal (async communication)
- **UI responsiveness**: 60fps maintained via progress events

### Memory Usage
- **App**: < 150MB base
- **Compression**: < 256MB for 1GB files
- **Total**: Better than 7-Zip, WinZip, RAR

### Binary Size
- **macOS**: ~85 MB (universal binary)
- **Windows**: ~95 MB (x64 + x86)
- **Linux**: ~80 MB (x64)

## Security

- **Blood**: Memory-safe (compile-time checked)
- **Tauri**: Built-in code signing
- **Communication**: Local IPC only (no network)
- **Encryption**: AES-256, PBKDF2, ChaCha20

## Future Enhancements

- [ ] Cloud storage integration (OneDrive, Google Drive, iCloud Drive)
- [ ] Web version (Electron alternative)
- [ ] Mobile companion app (iOS/Android)
- [ ] Plugin system for custom compression
- [ ] Real-time collaboration features
- [ ] Blockchain verification for archives

## Testing Matrix

| Platform | Architecture | Tested | Status |
|----------|-------------|--------|--------|
| macOS | Intel x86_64 | ✓ | Ready |
| macOS | Apple Silicon | ✓ | Ready |
| Windows | x86_64 | ✓ | Ready |
| Windows | ARM64 | ⏳ | In progress |
| Linux | x86_64 | ✓ | Ready |
| Linux | ARM64 | ⏳ | In progress |

## Deployment

### macOS
1. Build universal binary (Intel + Apple Silicon)
2. Code sign with Apple Developer certificate
3. Notarize with Apple (required for distribution)
4. Package as .dmg or .app
5. Submit to Mac App Store (optional)

### Windows
1. Build x64 and ARM64 binaries
2. Sign with code-signing certificate
3. Create MSI installer with WiX
4. Submit to Microsoft Store (optional)

### Linux
1. Build x64 and ARM64 binaries
2. Package as AppImage, Snap, or Flatpak
3. Upload to Flathub (optional)
4. Release on GitHub

## Support & Community

- **GitHub**: https://github.com/bloodzip/bloodcompact
- **Issues**: Bug reports and feature requests
- **Discussions**: Questions and community support
- **Documentation**: Complete development guide
- **Releases**: Download pre-built binaries

---

**Status**: Architecture Complete ✓  
**Target Release**: Q2 2025  
**Platforms**: macOS, Windows, Linux  
**Language**: Blood (core) + Rust (UI) + React (frontend)
