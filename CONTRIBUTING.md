# Contributing to Porkbun CLI

Thank you for your interest in contributing to Porkbun CLI!

## How to Contribute

I welcome contributions that enhance the CLI tool while maintaining its simplicity and reliability. Here are some ways you can help:

### Bug Reports

If you find a bug, please open an issue with:
- A clear description of the problem
- Steps to reproduce the issue
- Expected vs. actual behavior
- Your Python version and operating system

### Feature Suggestions

I'm open to suggestions that:
- Enhance domain and DNS management capabilities
- Improve user experience
- Add useful Porkbun API features
- Maintain the tool's simplicity

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes**
4. **Run the offline mocked tests** described below
5. **Commit with clear messages**: `git commit -m "Add feature: description"`
6. **Push to your fork**: `git push origin feature/your-feature-name`
7. **Open a Pull Request**

### Code Style

- Use consistent indentation (4 spaces for Python)
- Follow PEP 8 style guidelines
- Write clear, descriptive variable and function names
- Add docstrings for functions and classes
- Keep functions focused and single-purpose

### Testing

Before submitting a PR:

- Run `python -m unittest discover -s tests -v`; these tests mock API calls and need no credentials
- Check `porkbun --help` and the help for any changed command
- Verify table output formatting
- Test error handling (invalid domains, API errors, etc.)
- Ensure config file handling works correctly
- Check compatibility with Python 3.8 and later

### Areas for Contribution

**High Priority**:
- Bug fixes
- Error handling improvements
- Additional Porkbun API features
- Documentation improvements

**Medium Priority**:
- Improvements to bulk import and export
- Domain availability checks
- Certificate export error handling

**Low Priority**:
- Shell completion scripts
- Configuration management improvements
- Colored output options

### What I'm Not Looking For

To keep the tool simple and focused:
- Web UI or GUI
- Features unrelated to Porkbun API
- Complex dependencies
- Breaking changes to existing commands

## Development Setup

```bash
# Clone the repository
git clone https://github.com/actually-useful-ai/cli-porkbun.git
cd cli-porkbun

# Install the package with the existing development dependencies
python -m pip install -e '.[dev]'

# Run offline tests and check command help
python -m unittest discover -s tests -v
porkbun --help
porkbun dns create --help
```

### API Credentials

The default tests mock API responses and do not read real credentials or contact Porkbun.
Use temporary directories for configuration and certificate files in tests.
Live API testing is optional and requires a separate Porkbun account setup; mutation
commands can change DNS or incur registration charges. Never commit credentials or
exported private keys.

## Command Structure

The CLI follows this pattern:
```bash
porkbun <group> <command> [arguments] [options]
```

Commands:
- `porkbun domain list` - List all domains
- `porkbun domain search <domain>` - Check domain availability
- `porkbun dns list <domain>` - List DNS records
- `porkbun dns create <domain> <type> <content>` - Create DNS record
- `porkbun dns delete <domain> <id>` - Delete DNS record
- `porkbun dns upsert <domain> <type> <content>` - Create or update DNS record

## Questions?

Feel free to open an issue for any questions about contributing.

## License

Contributions are licensed under the [MIT License](LICENSE).
