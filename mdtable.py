#!/usr/bin/env python3
"""
Markdown Table CLI - Create, format, and convert markdown tables
"""
import sys
import csv
import json
import argparse
import re
from typing import List, Dict, Any
from io import StringIO


class MarkdownTable:
    """Represents a markdown table"""
    
    def __init__(self, headers: List[str], rows: List[List[str]], alignment: List[str] = None):
        self.headers = headers
        self.rows = rows
        self.alignment = alignment or ['left'] * len(headers)
    
    def to_markdown(self) -> str:
        """Convert to markdown format"""
        if not self.headers:
            return ""
        
        # Calculate column widths
        col_widths = [len(h) for h in self.headers]
        for row in self.rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Build header row
        header_cells = [self.headers[i].ljust(col_widths[i]) for i in range(len(self.headers))]
        header_line = "| " + " | ".join(header_cells) + " |"
        
        # Build separator row
        sep_cells = []
        for i, align in enumerate(self.alignment):
            width = col_widths[i]
            if align in ('center', 'c'):
                sep_cells.append(':' + '-' * (width - 2) + ':')
            elif align in ('right', 'r'):
                sep_cells.append('-' * (width - 1) + ':')
            else:  # left
                sep_cells.append(':' + '-' * (width - 1))
        sep_line = "| " + " | ".join(sep_cells) + " |"
        
        # Build data rows
        data_lines = []
        for row in self.rows:
            cells = []
            for i in range(len(self.headers)):
                cell = str(row[i]) if i < len(row) else ""
                cells.append(cell.ljust(col_widths[i]))
            data_lines.append("| " + " | ".join(cells) + " |")
        
        return "\n".join([header_line, sep_line] + data_lines)
    
    def to_csv(self) -> str:
        """Convert to CSV format"""
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(self.headers)
        writer.writerows(self.rows)
        return output.getvalue()
    
    def to_json(self) -> str:
        """Convert to JSON format"""
        data = []
        for row in self.rows:
            obj = {}
            for i, header in enumerate(self.headers):
                obj[header] = row[i] if i < len(row) else ""
            data.append(obj)
        return json.dumps(data, indent=2)
    
    def to_html(self) -> str:
        """Convert to HTML table"""
        lines = ['<table>', '  <thead>', '    <tr>']
        
        # Headers
        for header in self.headers:
            lines.append(f'      <th>{header}</th>')
        lines.extend(['    </tr>', '  </thead>', '  <tbody>'])
        
        # Rows
        for row in self.rows:
            lines.append('    <tr>')
            for cell in row:
                lines.append(f'      <td>{cell}</td>')
            lines.append('    </tr>')
        
        lines.extend(['  </tbody>', '</table>'])
        return '\n'.join(lines)
    
    def sort_by_column(self, column: str, reverse: bool = False):
        """Sort rows by column"""
        if column not in self.headers:
            raise ValueError(f"Column '{column}' not found")
        
        col_idx = self.headers.index(column)
        self.rows.sort(key=lambda row: row[col_idx] if col_idx < len(row) else "", reverse=reverse)
    
    def transpose(self):
        """Transpose the table (swap rows and columns)"""
        if not self.rows:
            return
        
        new_headers = [''] + [str(row[0]) if row else '' for row in self.rows]
        new_rows = []
        
        for i in range(len(self.headers)):
            new_row = [self.headers[i]]
            for row in self.rows:
                new_row.append(row[i] if i < len(row) else '')
            new_rows.append(new_row)
        
        self.headers = new_headers
        self.rows = new_rows
        self.alignment = ['left'] * len(new_headers)


def parse_markdown_table(content: str) -> MarkdownTable:
    """Parse markdown table from string"""
    lines = [line.strip() for line in content.strip().split('\n') if line.strip()]
    
    if len(lines) < 2:
        raise ValueError("Invalid markdown table: need at least header and separator")
    
    # Parse header
    header_line = lines[0]
    headers = [cell.strip() for cell in header_line.split('|')[1:-1]]
    
    # Parse alignment from separator
    sep_line = lines[1]
    sep_cells = [cell.strip() for cell in sep_line.split('|')[1:-1]]
    alignment = []
    for cell in sep_cells:
        if cell.startswith(':') and cell.endswith(':'):
            alignment.append('center')
        elif cell.endswith(':'):
            alignment.append('right')
        else:
            alignment.append('left')
    
    # Parse rows
    rows = []
    for line in lines[2:]:
        cells = [cell.strip() for cell in line.split('|')[1:-1]]
        rows.append(cells)
    
    return MarkdownTable(headers, rows, alignment)


def parse_alignment(align_str: str, num_cols: int) -> List[str]:
    """Parse alignment string"""
    if not align_str:
        return ['left'] * num_cols
    
    parts = align_str.split(',')
    alignment = []
    
    for part in parts:
        part = part.strip().lower()
        if part in ('left', 'l'):
            alignment.append('left')
        elif part in ('center', 'c'):
            alignment.append('center')
        elif part in ('right', 'r'):
            alignment.append('right')
        else:
            alignment.append('left')
    
    # Pad or trim to match column count
    while len(alignment) < num_cols:
        alignment.append('left')
    
    return alignment[:num_cols]


def cmd_from_csv(args):
    """Create markdown table from CSV"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        if not rows:
            print("Error: Empty CSV file", file=sys.stderr)
            return 1
        
        headers = rows[0]
        data_rows = rows[1:]
        alignment = parse_alignment(args.align, len(headers))
        
        table = MarkdownTable(headers, data_rows, alignment)
        print(table.to_markdown())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_from_json(args):
    """Create markdown table from JSON"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list) or not data:
            print("Error: JSON must be a non-empty array of objects", file=sys.stderr)
            return 1
        
        # Get headers
        if args.columns:
            headers = args.columns.split(',')
        else:
            headers = list(data[0].keys())
        
        # Extract rows
        rows = []
        for obj in data:
            row = [str(obj.get(h, '')) for h in headers]
            rows.append(row)
        
        alignment = parse_alignment(args.align, len(headers))
        table = MarkdownTable(headers, rows, alignment)
        print(table.to_markdown())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_create(args):
    """Create table from command line arguments"""
    try:
        headers = args.headers.split(',')
        rows = [row.split(',') for row in args.rows]
        alignment = parse_alignment(args.align, len(headers))
        
        table = MarkdownTable(headers, rows, alignment)
        print(table.to_markdown())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_format(args):
    """Format existing markdown table"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        table = parse_markdown_table(content)
        
        if args.align:
            table.alignment = parse_alignment(args.align, len(table.headers))
        
        print(table.to_markdown())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_to_csv(args):
    """Convert markdown table to CSV"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        table = parse_markdown_table(content)
        output = table.to_csv()
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"Written to {args.output}", file=sys.stderr)
        else:
            print(output, end='')
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_to_json(args):
    """Convert markdown table to JSON"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        table = parse_markdown_table(content)
        print(table.to_json())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_to_html(args):
    """Convert markdown table to HTML"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        table = parse_markdown_table(content)
        print(table.to_html())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_sort(args):
    """Sort table by column"""
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        table = parse_markdown_table(content)
        table.sort_by_column(args.by, args.desc)
        print(table.to_markdown())
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(
        description='Markdown Table CLI - Create, format, and convert markdown tables'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # from-csv command
    csv_parser = subparsers.add_parser('from-csv', help='Create table from CSV')
    csv_parser.add_argument('input', help='Input CSV file')
    csv_parser.add_argument('--align', help='Column alignment (e.g., left,center,right)')
    
    # from-json command
    json_parser = subparsers.add_parser('from-json', help='Create table from JSON')
    json_parser.add_argument('input', help='Input JSON file')
    json_parser.add_argument('--columns', help='Comma-separated column names')
    json_parser.add_argument('--align', help='Column alignment')
    
    # create command
    create_parser = subparsers.add_parser('create', help='Create table from arguments')
    create_parser.add_argument('--headers', required=True, help='Comma-separated headers')
    create_parser.add_argument('--rows', nargs='+', required=True, help='Comma-separated rows')
    create_parser.add_argument('--align', help='Column alignment')
    
    # format command
    format_parser = subparsers.add_parser('format', help='Format existing table')
    format_parser.add_argument('input', help='Input markdown file')
    format_parser.add_argument('--align', help='Column alignment')
    
    # to-csv command
    tocsv_parser = subparsers.add_parser('to-csv', help='Convert to CSV')
    tocsv_parser.add_argument('input', help='Input markdown file')
    tocsv_parser.add_argument('-o', '--output', help='Output file')
    
    # to-json command
    tojson_parser = subparsers.add_parser('to-json', help='Convert to JSON')
    tojson_parser.add_argument('input', help='Input markdown file')
    
    # to-html command
    tohtml_parser = subparsers.add_parser('to-html', help='Convert to HTML')
    tohtml_parser.add_argument('input', help='Input markdown file')
    
    # sort command
    sort_parser = subparsers.add_parser('sort', help='Sort table by column')
    sort_parser.add_argument('input', help='Input markdown file')
    sort_parser.add_argument('--by', required=True, help='Column name to sort by')
    sort_parser.add_argument('--desc', action='store_true', help='Sort descending')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'from-csv':
        return cmd_from_csv(args)
    elif args.command == 'from-json':
        return cmd_from_json(args)
    elif args.command == 'create':
        return cmd_create(args)
    elif args.command == 'format':
        return cmd_format(args)
    elif args.command == 'to-csv':
        return cmd_to_csv(args)
    elif args.command == 'to-json':
        return cmd_to_json(args)
    elif args.command == 'to-html':
        return cmd_to_html(args)
    elif args.command == 'sort':
        return cmd_sort(args)


if __name__ == '__main__':
    sys.exit(main())
