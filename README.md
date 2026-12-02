# Porkbun CLI

A command-line interface for managing domains and DNS records through the [Porkbun API](https://porkbun.com/api/json/v3/documentation).

## Features

- Domain listing, availability checks, registration, and nameserver management
- DNS record creation, listing, editing, deletion, and upsert
- URL forwarding management
- DNS import and export in JSON or CSV
- TLS certificate retrieval and optional interactive menus
- Formatted table output

## Installation

Python 3.8 or later is required.

```bash
git clone https://github.com/actually-useful-ai/cli-porkbun.git
cd cli-porkbun
python -m pip install .
```

For interactive menus, install the optional dependency:

```bash
python -m pip install '.[interactive]'
```

## Configuration

1. Log in to [Porkbun.com](https://porkbun.com).
2. Go to **Account > API Access** and generate an API key and secret key.
3. Enable API access for the account and domains you want to manage.
4. Run the setup command:

```bash
porkbun configure
```

Both credential prompts hide input. Credentials are stored in plaintext at
`~/.config/porkbun-cli/config.json`, with owner-only file permissions on POSIX systems.

## Usage

### Domain Commands

```bash
porkbun domain list
porkbun domain search example.com
porkbun domain ns example.com
porkbun domain ns-set example.com ns1.example.net ns2.example.net
porkbun domain ssl example.com --output example
```

`domain buy` registers a domain and prompts for confirmation before purchase.

### DNS Commands

```bash
# List records
porkbun dns list example.com

# Create A, CNAME, and root MX records
porkbun dns create example.com A 192.0.2.1 --name www
porkbun dns create example.com CNAME target.example.com --name blog
porkbun dns create example.com MX mail.example.com --prio 10

# Create or update a record
porkbun dns upsert example.com A 192.0.2.2 --name www

# Delete by record ID
porkbun dns delete example.com 123456789
```

### Other Commands

```bash
porkbun ping
porkbun url list example.com
porkbun bulk export example.com --output records.json
porkbun bulk import records.json --dry-run
porkbun interactive
```

Use `porkbun --help` or a subcommand's `--help` for arguments and options.
After installation, `python -m porkbun_cli` and `python porkbun.py` run the same CLI.

## Dependencies and Limits

- `requests` handles HTTP requests; `tabulate` formats tables.
- `questionary` is optional and required for interactive menus.
- API operations require network access and valid Porkbun credentials with API access enabled.
- Availability checks use pricing information, the local `whois` command when available,
  and an RDAP fallback. The result can be unknown when those checks fail.
- API requests use a 30-second timeout; live API behavior is not covered by the mocked tests.
- TLS export writes `.crt` and `.key` files; the command-line interface also writes `.ca`.
  Private-key files use owner-only permissions on POSIX systems. Keep credentials and exported keys out of version control.

## File Structure

```text
cli-porkbun/
├── porkbun.py          # Launcher for the installed package
├── pyproject.toml      # Package metadata, dependencies, and tool configuration
├── requirements.txt   # Dependency list including interactive support
├── src/porkbun_cli/    # API wrapper, CLI, and interactive menus
├── tests/             # Offline mocked tests
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and offline test commands.

## API Reference

Uses Porkbun API v3 at `https://api.porkbun.com/api/json/v3`.
See the [official documentation](https://porkbun.com/api/json/v3/documentation).

## License

MIT License. See [LICENSE](LICENSE).
