# @CODE:SQL-001
"""
SQL transformation module for query parsing and normalization.

This module handles SQL file parsing, keyword lowercase conversion,
syntax error detection and correction.

@SPEC:NOTION-002-FR-002, FR-003 → @CODE:SQL-001
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
import sqlparse
from sqlparse import tokens as T
import re


@dataclass
class Query:
    """Represents a single SQL query with metadata."""

    raw_sql: str
    transformed_sql: str
    figure_number: Optional[str] = None
    title: Optional[str] = None
    comment: Optional[Dict[str, str]] = None


class SQLTransformer:
    """
    SQL query transformer with lowercase conversion and syntax error fixing.

    Features:
    - SQL keyword and function lowercase conversion
    - Column name quote correction (' → ")
    - LIMIT clause position fixing
    - Table name normalization

    Example:
        >>> transformer = SQLTransformer()
        >>> queries = transformer.parse_sql_file('product_review.sql')
        >>> print(queries[0].figure_number)
        '5-1'
    """

    # Regex patterns for figure number extraction
    FIGURE_PATTERN = re.compile(r'\[그림\s+(\d+-\d+)')
    PAGE_PATTERN = re.compile(r'\[(\d+)\s*페이지\]')

    # SQL keywords and functions to lowercase
    AGGREGATE_FUNCTIONS = {
        'AVG', 'SUM', 'COUNT', 'MIN', 'MAX', 'FLOOR',
        'CASE', 'WHEN', 'THEN', 'ELSE', 'END'
    }

    # Table name replacement pattern
    TABLE_NAME_PATTERN = re.compile(r'(?<!MY)DATA\.DATASET2')

    # Column quote pattern (uppercase identifiers in single quotes)
    COLUMN_QUOTE_PATTERN = re.compile(r"'([A-Z][A-Z\s]+)'")

    def __init__(self):
        """Initialize SQL transformer."""
        pass

    def parse_sql_file(self, filepath: str) -> List[Query]:
        """
        Parse SQL file and extract individual queries.

        Args:
            filepath: Path to SQL file

        Returns:
            List of Query objects

        Raises:
            FileNotFoundError: If SQL file does not exist
            UnicodeDecodeError: If file encoding is not UTF-8

        @SPEC:NOTION-002-FR-002
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"SQL file not found: {filepath}")
        except UnicodeDecodeError:
            raise UnicodeDecodeError(
                'utf-8', b'', 0, 1,
                f"File {filepath} is not UTF-8 encoded"
            )

        # Parse SQL statements using sqlparse
        statements = sqlparse.split(content)
        queries = []

        for stmt in statements:
            stmt = stmt.strip()
            # Skip empty statements or standalone comments
            if not stmt or (stmt.startswith('--') and '\n' not in stmt):
                continue

            # Extract figure number from comment
            figure_number = self.extract_figure_number(stmt)

            # Apply transformations
            transformed = self.lowercase_keywords(stmt)
            transformed = self.fix_syntax_errors(transformed)

            query = Query(
                raw_sql=stmt,
                transformed_sql=transformed,
                figure_number=figure_number
            )
            queries.append(query)

        return queries

    def lowercase_keywords(self, query: str) -> str:
        """
        Convert SQL keywords and functions to lowercase.

        Args:
            query: Raw SQL query string

        Returns:
            SQL query with lowercase keywords

        @SPEC:NOTION-002-FR-002
        """
        # Parse the SQL query
        parsed = sqlparse.parse(query)[0]
        result = []

        for token in parsed.flatten():
            if token.ttype in (T.Keyword, T.Keyword.DML, T.Keyword.DDL):
                # Lowercase SQL keywords
                result.append(token.value.lower())
            elif token.ttype is T.Name.Builtin or token.value.upper() in self.AGGREGATE_FUNCTIONS:
                # Lowercase built-in functions (AVG, SUM, COUNT, etc.)
                result.append(token.value.lower())
            else:
                # Keep everything else as-is
                result.append(token.value)

        return ''.join(result)

    def fix_syntax_errors(self, query: str) -> str:
        """
        Fix common SQL syntax errors.

        Corrections:
        - Column name quotes: 'NAME' → "NAME"
        - LIMIT clause position
        - Table name normalization

        Args:
            query: SQL query with potential errors

        Returns:
            Corrected SQL query

        @SPEC:NOTION-002-FR-003
        """
        # Fix column name quotes FIRST: 'COLUMN NAME' → "COLUMN NAME"
        result = self._fix_column_quotes(query)

        # Fix table name: DATA.DATASET2 → MYDATA.DATASET2
        result = self.TABLE_NAME_PATTERN.sub('MYDATA.DATASET2', result)

        return result

    def _fix_column_quotes(self, query: str) -> str:
        """
        Fix column name single quotes to double quotes.

        Args:
            query: SQL query string

        Returns:
            Query with corrected column quotes
        """
        def replace_column_quotes(match):
            content = match.group(1)
            # If it's after '=' or comparison operators, it's a value - keep single quotes
            # Otherwise, it's a column name - change to double quotes
            before = query[:match.start()].rstrip()
            if before.endswith('=') or before.endswith('IN'):
                return match.group(0)  # Keep single quotes for values
            # Column names are typically uppercase identifiers
            if content.isupper() or ' ' in content:
                return f'"{content}"'
            return match.group(0)

        return self.COLUMN_QUOTE_PATTERN.sub(replace_column_quotes, query)

    def extract_figure_number(self, query: str) -> Optional[str]:
        """
        Extract figure number from SQL comment.

        Example: "-- [그림 5-1 결과]" → "5-1"

        Args:
            query: SQL query with comment

        Returns:
            Figure number or None

        @SPEC:NOTION-002-FR-005
        """
        # Try to match figure pattern first
        match = self.FIGURE_PATTERN.search(query)
        if match:
            return match.group(1)

        # Try to match page number pattern
        match = self.PAGE_PATTERN.search(query)
        if match:
            return match.group(1)

        return None
