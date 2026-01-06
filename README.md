# Apple Address Book to VCF Converter
## Overview
This Python script converts an Apple (iOS) Address Book SQLite database to a standard VCF 3.0 (vCard) file format.

## Features
- **SQLite Database Support**: Reads contacts from macOS Address Book SQLite database
- **VCF Export**: Converts contacts to standard VCF version 3.0
- **Contact Information Handling**: Currently, the following fields get exported:
  - Full name
  - Phone numbers (Mobile, Work, Home)
  - Email addresses (Work, Home)
  - Organization name
  - Website URL

## Requirements
- Python 3.8+

## Usage
```bash
python abtovcf.py [-h] [-i INPUT_FILE] [-o OUTPUT_FILE] [-v]
```

### Command-line Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `-i, --input` | Path to the Address Book SQLite database | `./AddressBook.sqlitedb` |
| `-o, --output` | Path for the output VCF file | `./contacts.vcf` |
| `-v, --verbose` | Show additional information | `False` |
| `-h, --help` | Show help message | - |


## Limitations
- Designed specifically for iOS Address Books, tested on iOS 12
- `AddressBook.sqlitedb` must be manually extracted from a backup using external tools, such as [iTunes Backup Explorer](https://github.com/MaxiHuHe04/iTunes-Backup-Explorer)
- May not preserve all complex contact details such as honorary prefix/suffix or notes

## Disclaimer

This script is provided "as-is" without warranty. Always backup your contacts before conversion.