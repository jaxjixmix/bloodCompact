# Contributing to BloodZip

Thank you for your interest in contributing to BloodZip! We welcome developers, designers, and documentation contributors.

## 📋 Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and improve
- Report issues responsibly
- No harassment or discrimination

## 🚀 Getting Started

### Prerequisites
- macOS 10.13 or later
- Blood language compiler
- Git

### Local Development Setup

```bash
# Clone the repository
git clone https://github.com/bloodzip/bloodcompact.git
cd bloodcompact

# Read the documentation
cat START_HERE.md

# For developers
cat QUICK_START.md
```

## 🔄 Development Workflow

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/my-feature`
3. **Make changes** following code style guidelines
4. **Test** thoroughly: `blood test`
5. **Commit** with clear messages
6. **Push** to your fork
7. **Create** a Pull Request with description

## 📝 Code Style

### Blood Language Conventions
- Use snake_case for functions and variables
- Use PascalCase for types and modules
- Namespace everything (e.g., `namespace bloodzip.compress`)
- Limit functions to 50 lines when possible
- Use Result<T, E> for error handling
- Add doc comments to public functions

### Example
```blood
/// Compress files with specified algorithm
/// Returns (output_file, progress) on success
pub fn compress_files(
    input_paths: Vec<str>,
    output_file: str,
    config: Config
) -> Result<(str, Progress), str> needs { std.sys.Fs } {
    // Implementation
    Ok((output_file.clone(), progress))
}
```

## 🐛 Reporting Issues

### Bug Reports
Include:
- **Reproduction steps** (exact commands)
- **Expected behavior**
- **Actual behavior**
- **macOS version**
- **BloodZip version**
- **Files/size** that triggered issue

### Feature Requests
Include:
- **Use case** (why you need it)
- **Proposed solution**
- **Alternative approaches**
- **Impact** (how many users?)

## 📚 Documentation

### What We Need
- API documentation
- Tutorial guides
- Troubleshooting guides
- Performance benchmarks
- Case studies

### Format
- Markdown for all docs
- Code examples with syntax highlighting
- Clear headings and structure
- Cross-references where appropriate

## 🧪 Testing

### Required Tests
- [ ] Unit tests for new functions
- [ ] Integration tests for workflows
- [ ] Performance benchmarks
- [ ] Compatibility tests (7-Zip, WinZip, RAR)

### Running Tests
```bash
# All tests
blood test

# Specific module
blood test compress.blood

# With coverage
blood test --coverage

# Benchmarks
blood bench
```

## 📦 Module Guidelines

### Creating a New Module
1. **Namespace** - Use `namespace bloodzip.module_name`
2. **Dependencies** - List in `needs { ... }`
3. **Exports** - Mark public functions with `pub`
4. **Error Handling** - Use Result<T, E>
5. **Documentation** - Add /// comments

### Module Structure
```blood
/// Module documentation
namespace bloodzip.my_module

/// Function documentation
pub fn my_function(param: str) -> Result<str, str> needs { std.sys.Fs } {
    // Implementation
    Ok("result".to_string())
}
```

## 🔒 Security

### Before Submitting
- [ ] No hardcoded secrets
- [ ] No plaintext passwords
- [ ] No directory traversal vulnerabilities
- [ ] No command injection vectors
- [ ] No memory safety issues
- [ ] No unhandled panics

### Security Patches
Email security@bloodzip.app with:
- Vulnerability description
- Reproduction steps
- Proposed fix
- Your contact info

**Do not** post security issues publicly.

## 🎯 Priority Areas

### High Priority
- [ ] DEFLATE compression optimization
- [ ] LZMA2 compression support
- [ ] Archive repair algorithms
- [ ] macOS Finder integration

### Medium Priority
- [ ] Performance benchmarking
- [ ] Documentation improvements
- [ ] User experience feedback
- [ ] Compatibility testing

### Low Priority
- [ ] Cosmetic UI improvements
- [ ] Additional languages
- [ ] Windows/Linux ports

## 📈 Review Process

1. **Automated checks** - Code style, tests, security
2. **Code review** - Team reviews for quality
3. **Performance review** - Benchmarks vs baseline
4. **Security review** - Vulnerability check
5. **Merge** - Approve and merge to main

### Review Timeline
- Simple fixes: 1-2 days
- Medium changes: 3-5 days
- Large features: 1-2 weeks

## 💰 Compensation

### Acknowledgment
- Your name in CONTRIBUTORS.md
- GitHub profile link
- Commit attribution

### Bounties (Coming Soon)
We plan to offer bounties for:
- Bug fixes ($10-$100)
- Features ($100-$1000)
- Performance improvements ($50-$500)

## 📞 Questions?

- **GitHub Issues** - Technical questions
- **Discussions** - General discussion
- **Email** - dev@bloodzip.app
- **Discord** - Community chat (coming soon)

## 📄 Legal

By contributing, you agree to:
- License your code under our commercial license
- Grant BloodZip rights to your contributions
- Represent you have authority to contribute
- Your contributions don't violate third-party rights

## 🎓 Learning Resources

### Blood Language
- Read `/Users/mojics/blood-mac-cleaner/` examples
- Study type system and error handling
- Learn dependency injection with `needs`

### Compression Algorithms
- DEFLATE: RFC 1951
- LZMA2: XZ Utils documentation
- Brotli: Google GitHub repository

### macOS Development
- Apple Human Interface Guidelines
- Cocoa Framework documentation
- FSEvents programming guide

---

**Thank you for contributing to BloodZip! Together we'll build the best compression tool for macOS.**

Questions? Open an issue or email dev@bloodzip.app
