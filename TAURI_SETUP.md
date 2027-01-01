# Tauri Setup Guide - BloodZip Desktop

This guide explains how to build BloodZip as a cross-platform desktop application using Tauri + React.

## Prerequisites

### For All Platforms
1. **Node.js** (16+): https://nodejs.org/
2. **Rust**: https://rustup.rs/
3. **Blood Compiler**: https://bloodlang.org/ (for core compression)
4. **Git**: https://git-scm.com/

### macOS Additional
- Xcode Command Line Tools: `xcode-select --install`
- Apple Developer Certificate (for signing)

### Windows Additional
- Visual Studio 2019+ (Community edition OK)
- Windows 10/11 SDK
- Code signing certificate (for distribution)

### Linux Additional
- `libssl-dev`: `sudo apt-get install libssl-dev`
- `libgtk-3-dev`: `sudo apt-get install libgtk-3-dev`
- `librsvg2-dev`: `sudo apt-get install librsvg2-dev`
- `patchelf`: `sudo apt-get install patchelf`

## Quick Start

### 1. Install Tauri CLI

```bash
npm install -g @tauri-apps/cli
```

### 2. Create Tauri Project Structure

```bash
cd /Users/mojics/orca/workspaces/research-stuff/bloodcompact

# Create desktop app directory
mkdir -p desktop
cd desktop

# Initialize npm project
npm init -y

# Install dependencies
npm install react react-dom
npm install -D @vitejs/plugin-react vite
npm install -D @tauri-apps/cli @tauri-apps/api
npm install -D typescript @types/react @types/react-dom
```

### 3. Initialize Tauri

```bash
npm run tauri init

# When prompted:
# - App Name: BloodZip
# - Window Title: BloodZip
# - Dist Directory: dist
# - Dev Server URL: http://localhost:5173
# - Dev Command: npm run dev
# - Build Command: npm run build
```

### 4. Build Blood Core

```bash
cd ../core

# Build for native platform
blood build --release bloodzip

# Output: ./target/release/bloodzip
```

### 5. Update Tauri Backend

The Tauri backend calls Blood CLI for compression:

```rust
// src-tauri/src/main.rs

use tauri::command;
use std::process::Command;

#[command]
async fn compress(files: Vec<String>, output: String, level: i32) -> Result<String, String> {
    let mut cmd = Command::new("./bloodzip");
    cmd.arg("--compress")
       .arg(format!("--level={}", level))
       .args(&files)
       .arg(&output);
    
    match cmd.output() {
        Ok(output) => {
            if output.status.success() {
                Ok(String::from_utf8_lossy(&output.stdout).to_string())
            } else {
                Err(String::from_utf8_lossy(&output.stderr).to_string())
            }
        }
        Err(e) => Err(format!("Failed to execute: {}", e)),
    }
}

#[command]
async fn extract(archive: String, output: String) -> Result<String, String> {
    let mut cmd = Command::new("./bloodzip");
    cmd.arg("--extract")
       .arg(&archive)
       .arg("--output")
       .arg(&output);
    
    match cmd.output() {
        Ok(output) => {
            if output.status.success() {
                Ok(String::from_utf8_lossy(&output.stdout).to_string())
            } else {
                Err(String::from_utf8_lossy(&output.stderr).to_string())
            }
        }
        Err(e) => Err(format!("Failed to execute: {}", e)),
    }
}

#[tauri::command]
fn greet(name: &str) -> String {
    format!("Hello, {}!", name)
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![compress, extract, greet])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
```

### 6. Create React UI

```typescript
// desktop/src/App.tsx

import { invoke } from '@tauri-apps/api/tauri';
import { useState } from 'react';

function App() {
  const [greetMsg, setGreetMsg] = useState('');
  const [name, setName] = useState('');

  async function greet() {
    setGreetMsg(await invoke('greet', { name }));
  }

  return (
    <div>
      <h1>BloodZip</h1>
      <input
        onChange={(e) => setName(e.currentTarget.value)}
        placeholder="Enter a name..."
      />
      <button onClick={() => greet()}>Greet</button>
      <p>{greetMsg}</p>
    </div>
  );
}

export default App;
```

### 7. Configure Vite

```typescript
// desktop/vite.config.ts

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
})
```

### 8. Run Development Server

```bash
cd desktop

# Terminal 1: Start Vite dev server
npm run dev

# Terminal 2: Start Tauri dev app
npm run tauri dev
```

### 9. Build for Distribution

```bash
cd desktop

# Build for current platform
npm run tauri build

# Build for specific target (macOS example)
npm run tauri build -- --target universal-apple-darwin

# Outputs:
# - macOS: BloodZip.app, BloodZip.app.tar.gz
# - Windows: BloodZip_x.x.x_x64_en-US.msi
# - Linux: bloodzip_x.x.x_amd64.AppImage
```

## Configuration

### tauri.conf.json

```json
{
  "build": {
    "devPath": "http://localhost:5173",
    "frontendDist": "dist",
    "beforeDevCommand": "npm run dev",
    "beforeBuildCommand": "npm run build",
    "devUrl": "http://localhost:5173",
    "frontendDist": "../dist"
  },
  "app": {
    "windows": [
      {
        "title": "BloodZip",
        "width": 900,
        "height": 700,
        "resizable": true,
        "fullscreen": false
      }
    ]
  },
  "security": {
    "csp": null
  }
}
```

## Platform-Specific Features

### macOS Finder Integration

```rust
// src-tauri/src/platform/macos.rs

use cocoa::foundation::{NSString, NSArray};
use cocoa::appkit::NSPasteboard;

pub fn register_context_menu() {
    // Register Services with Finder
    // Uses NSServicesRequest API
    println!("macOS: Registering Finder Services");
}
```

### Windows Explorer Integration

```rust
// src-tauri/src/platform/windows.rs

use winreg::RegKey;

pub fn register_context_menu() {
    // Add to Windows Registry:
    // HKEY_CLASSES_ROOT\*\shell\BloodZip Compress
    println!("Windows: Registering Explorer Context Menu");
}
```

### Linux File Manager Integration

```rust
// src-tauri/src/platform/linux.rs

use std::fs;

pub fn register_context_menu() {
    // Create .desktop files for Nautilus/Dolphin
    // Place in ~/.local/share/nautilus/scripts/
    println!("Linux: Registering File Manager Integration");
}
```

## Build Targets

### macOS
```bash
# Intel only
npm run tauri build -- --target x86_64-apple-darwin

# Apple Silicon only
npm run tauri build -- --target aarch64-apple-darwin

# Universal (both)
npm run tauri build -- --target universal-apple-darwin
```

### Windows
```bash
# x86_64
npm run tauri build -- --target x86_64-pc-windows-msvc

# ARM64
npm run tauri build -- --target aarch64-pc-windows-msvc
```

### Linux
```bash
# x86_64
npm run tauri build -- --target x86_64-unknown-linux-gnu

# ARM64
npm run tauri build -- --target aarch64-unknown-linux-gnu
```

## Signing & Notarization

### macOS Notarization

```bash
# Create signing certificate first
# Then in tauri.conf.json:

{
  "tauri": {
    "cli": {
      "bundle": {
        "macOS": {
          "signingIdentity": "Developer ID Application: Your Name",
          "provider": "apple",
          "providerShortTeam": "ABCDE12345"
        }
      }
    }
  }
}
```

### Windows Code Signing

```bash
# In src-tauri/Cargo.toml:

[package.metadata.maturin]
author = "BloodZip"
requires-python = ">=3.7"

# Create certificate and sign:
signtool sign /f certificate.pfx /p password /t http://timestamp.server bloodzip.exe
```

## Packaging for Distribution

### macOS DMG
```bash
npm run tauri build -- --target universal-apple-darwin

# Output: src-tauri/target/universal-apple-darwin/release/bundle/dmg/
# File: BloodZip_x.x.x_universal.dmg
```

### Windows MSI
```bash
npm run tauri build -- --target x86_64-pc-windows-msvc

# Output: src-tauri/target/x86_64-pc-windows-msvc/release/bundle/msi/
# File: BloodZip_x.x.x_x64_en-US.msi
```

### Linux AppImage
```bash
npm run tauri build -- --target x86_64-unknown-linux-gnu

# Output: src-tauri/target/x86_64-unknown-linux-gnu/release/bundle/appimage/
# File: bloodzip_x.x.x_amd64.AppImage
```

## Troubleshooting

### Tauri Dev Crashes
```bash
# Clear cache and rebuild
rm -rf node_modules
npm install
npm run tauri dev
```

### Blood CLI Not Found
```bash
# Ensure bloodzip binary is in PATH:
export PATH=$PATH:/path/to/bloodzip/target/release
npm run tauri dev
```

### macOS Signing Fails
```bash
# List available certificates:
security find-identity -v -p codesigning

# Update signingIdentity in tauri.conf.json
```

### Windows Build Fails
```bash
# Install Visual Studio Build Tools:
# https://visualstudio.microsoft.com/downloads/
# Select "Desktop development with C++"
```

## Resources

- **Tauri Docs**: https://tauri.app/
- **Tauri GitHub**: https://github.com/tauri-apps/tauri
- **React Docs**: https://react.dev/
- **Vite Docs**: https://vitejs.dev/

## Next Steps

1. Start with macOS build (simplest)
2. Test on Windows and Linux
3. Set up CI/CD for automated builds
4. Submit to app stores (Mac App Store, Microsoft Store, Flathub)
5. Release on GitHub

---

**Status**: Ready to implement  
**Time to first build**: 1-2 hours  
**Time to production**: 4-6 weeks
