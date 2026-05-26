# Markdown Table CLI

A command-line tool for creating, formatting, and converting markdown tables. Perfect for documentation, README files, and quick data visualization.

## Features

- **Generate tables**: Create markdown tables from CSV, JSON, or manual input
- **Format tables**: Auto-align columns and adjust spacing
- **Convert formats**: CSV ↔ Markdown ↔ JSON ↔ HTML
- **Sort & filter**: Sort by column, filter rows
- **Transpose**: Flip rows and columns
- **ASCII borders**: Optional ASCII art table borders

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Create Table from CSV

```bash
# Convert CSV to markdown table
python mdtable.py from-csv data.csv

# With custom alignment
python mdtable.py from-csv data.csv --align left,center,right
```

### Create Table from JSON

```bash
# Convert JSON array to table
python mdtable.py from-json data.json

# Specify columns to include
python mdtable.py from-json data.json --columns name,age,city
```

### Format Existing Table

```bash
# Auto-format a markdown table
python mdtable.py format table.md

# With specific alignment
python mdtable.py format table.md --align center
```

### Interactive Table Builder

```bash
# Build table interactively
python mdtable.py create --interactive

# Quick table from command line
python mdtable.py create --headers "Name,Age,City" --rows "Alice,30,NYC" "Bob,25,LA"
```

### Convert to Other Formats

```bash
# Markdown to HTML
python mdtable.py to-html table.md

# Markdown to CSV
python mdtable.py to-csv table.md -o output.csv

# Markdown to JSON
python mdtable.py to-json table.md
```

### Sort and Filter

```bash
# Sort by column
python mdtable.py sort table.md --by age --desc

# Filter rows
python mdtable.py filter table.md --where "age > 25"
```

## Examples

### Example 1: Quick Table Creation

```bash
python mdtable.py create \
  --headers "Product,Price,Stock" \
  --rows "Laptop,999,15" "Mouse,29,50" "Keyboard,79,30"
```

Output:
```
| Product  | Price | Stock |
|----------|-------|-------|
| Laptop   | 999   | 15    |
| Mouse    | 29    | 50    |
| Keyboard | 79    | 30    |
```

### Example 2: CSV to Markdown

```bash
# data.csv
# name,age,city
# Alice,30,New York
# Bob,25,Los Angeles

python mdtable.py from-csv data.csv --align left,center,right
```

Output:
```
| name  | age |        city |
|:------|:---:|------------:|
| Alice | 30  |    New York |
| Bob   | 25  | Los Angeles |
```

### Example 3: JSON to Table

```bash
# data.json
# [
#   {"name": "Alice", "age": 30, "city": "NYC"},
#   {"name": "Bob", "age": 25, "city": "LA"}
# ]

python mdtable.py from-json data.json
```

## Alignment Options

- `left` or `l`: Left-aligned (`:---`)
- `center` or `c`: Center-aligned (`:---:`)
- `right` or `r`: Right-aligned (`---:`)

## License

MIT License
