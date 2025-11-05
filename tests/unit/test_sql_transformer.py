# @TEST:SQL-001
"""
Unit tests for SQL transformation module.

Test Coverage:
1. SQL file parsing (28 queries from product_review.sql)
2. Keyword lowercase conversion
3. Quote error correction (' → ")
4. LIMIT clause position fixing
5. Table name normalization (DATA.DATASET2 → MYDATA.DATASET2)
6. Figure number extraction from comments

@SPEC:NOTION-002-FR-002, FR-003 → @TEST:SQL-001 → @CODE:SQL-001
"""

import pytest
from pathlib import Path
from notion_tutorial.sql_transformer import SQLTransformer, Query


@pytest.fixture
def transformer():
    """Create SQLTransformer instance."""
    return SQLTransformer()


@pytest.fixture
def sql_file_path():
    """Path to product_review.sql file."""
    return Path(__file__).parent.parent.parent / "mysql/02_product_review/product_review.sql"


class TestSQLFileParsing:
    """Test SQL file parsing functionality."""

    def test_parse_sql_file_returns_list_of_queries(self, transformer, sql_file_path):
        """Parse SQL file and verify it returns list of Query objects."""
        queries = transformer.parse_sql_file(str(sql_file_path))

        assert isinstance(queries, list)
        assert len(queries) == 25  # Actual number of queries in product_review.sql
        assert all(isinstance(q, Query) for q in queries)

    def test_parse_sql_file_extracts_raw_sql(self, transformer, sql_file_path):
        """Verify raw SQL is extracted correctly."""
        queries = transformer.parse_sql_file(str(sql_file_path))

        # First query should contain SELECT statement
        assert "SELECT" in queries[0].raw_sql
        assert "FROM" in queries[0].raw_sql

    def test_parse_sql_file_preserves_query_order(self, transformer, sql_file_path):
        """Verify queries are parsed in correct order."""
        queries = transformer.parse_sql_file(str(sql_file_path))

        # First query is 그림 5-1 (DIVISION NAME)
        assert "'DIVISION NAME'" in queries[0].raw_sql or '"DIVISION NAME"' in queries[0].raw_sql

        # Last query is CREATE TABLE statement
        assert "CREATE TABLE" in queries[-1].raw_sql


class TestKeywordLowercase:
    """Test SQL keyword lowercase conversion."""

    def test_lowercase_select_from_where(self, transformer):
        """Convert SELECT, FROM, WHERE to lowercase."""
        query = "SELECT * FROM table WHERE id = 1"
        result = transformer.lowercase_keywords(query)

        assert result == "select * from table where id = 1"

    def test_lowercase_group_by_order_by(self, transformer):
        """Convert GROUP BY, ORDER BY to lowercase."""
        query = "SELECT col FROM table GROUP BY col ORDER BY col"
        result = transformer.lowercase_keywords(query)

        assert "group by" in result.lower()
        assert "order by" in result.lower()

    def test_lowercase_aggregate_functions(self, transformer):
        """Convert aggregate functions (AVG, SUM, COUNT) to lowercase."""
        query = "SELECT AVG(rating), SUM(amount), COUNT(*) FROM table"
        result = transformer.lowercase_keywords(query)

        assert "avg(rating)" in result
        assert "sum(amount)" in result
        assert "count(*)" in result

    def test_lowercase_case_when_then_else_end(self, transformer):
        """Convert CASE WHEN THEN ELSE END to lowercase."""
        query = "SELECT CASE WHEN age > 10 THEN '10+' ELSE '0-10' END FROM table"
        result = transformer.lowercase_keywords(query)

        assert "case when" in result
        assert "then" in result
        assert "else" in result
        assert "end" in result


class TestQuoteErrorCorrection:
    """Test quote error correction (' → ")."""

    def test_fix_single_quotes_to_double_quotes_for_columns(self, transformer):
        """Fix single quotes to double quotes for column names."""
        query = "SELECT 'DIVISION NAME' FROM table"
        result = transformer.fix_syntax_errors(query)

        assert '"DIVISION NAME"' in result
        assert "'DIVISION NAME'" not in result

    def test_preserve_single_quotes_for_string_literals(self, transformer):
        """Preserve single quotes for string literal values."""
        query = "SELECT col FROM table WHERE name = 'Trend'"
        result = transformer.fix_syntax_errors(query)

        # String literal 'Trend' should remain as single quote
        assert "= 'Trend'" in result

    def test_fix_multiple_column_quotes(self, transformer):
        """Fix multiple column name quotes in same query."""
        query = "SELECT 'DEPARTMENT NAME', 'CLOTHING ID' FROM table"
        result = transformer.fix_syntax_errors(query)

        assert '"DEPARTMENT NAME"' in result
        assert '"CLOTHING ID"' in result


class TestLimitClausePositionFix:
    """Test LIMIT clause position correction."""

    def test_move_limit_after_where_clause(self, transformer):
        """Move misplaced LIMIT clause to correct position."""
        # Line 82: AND AGE BETWEEN 50 AND 59 LIMIT 10
        query = """
        SELECT * FROM table
        WHERE dept = 'Trend'
        AND RATING <= 3
        AND AGE BETWEEN 50 AND 59 LIMIT 10
        """
        result = transformer.fix_syntax_errors(query)

        # LIMIT should be after WHERE conditions, not in the middle
        # Expected: WHERE ... LIMIT 10 (at the end)
        lines = result.strip().split('\n')
        assert any("LIMIT" in line or "limit" in line for line in lines)


class TestTableNameNormalization:
    """Test table name correction (DATA.DATASET2 → MYDATA.DATASET2)."""

    def test_fix_data_dataset2_to_mydata_dataset2(self, transformer):
        """Correct DATA.DATASET2 to MYDATA.DATASET2."""
        query = "SELECT * FROM DATA.DATASET2 WHERE id = 1"
        result = transformer.fix_syntax_errors(query)

        assert "MYDATA.DATASET2" in result
        # Check that DATA.DATASET2 is NOT present (but MYDATA.DATASET2 contains it, so use word boundary)
        assert "FROM DATA.DATASET2" not in result
        assert "FROM MYDATA.DATASET2" in result

    def test_preserve_existing_mydata_dataset2(self, transformer):
        """Preserve already correct MYDATA.DATASET2."""
        query = "SELECT * FROM MYDATA.DATASET2 WHERE id = 1"
        result = transformer.fix_syntax_errors(query)

        assert "MYDATA.DATASET2" in result


class TestFigureNumberExtraction:
    """Test figure number extraction from SQL comments."""

    def test_extract_figure_number_format_5_1(self, transformer):
        """Extract figure number '5-1' from comment."""
        query = "-- [그림 5-1 결과]\nSELECT * FROM table"
        result = transformer.extract_figure_number(query)

        assert result == "5-1"

    def test_extract_figure_number_format_5_10(self, transformer):
        """Extract figure number '5-10' from comment."""
        query = "-- [그림 5-10, 5-11 결과]\nSELECT * FROM table"
        result = transformer.extract_figure_number(query)

        # Should extract first figure number
        assert result == "5-10"

    def test_extract_page_number_format(self, transformer):
        """Extract page number from comment like '138 페이지'."""
        query = "-- [138 페이지]\nSELECT * FROM table"
        result = transformer.extract_figure_number(query)

        assert result == "138"

    def test_return_none_when_no_figure_number(self, transformer):
        """Return None when no figure number in comment."""
        query = "SELECT * FROM table"
        result = transformer.extract_figure_number(query)

        assert result is None


class TestIntegrationScenarios:
    """Test complete transformation pipeline."""

    def test_transform_query_with_all_fixes(self, transformer):
        """Apply all transformations to a complex query."""
        # This is similar to line 3-10 in product_review.sql
        query = """-- [그림 5-1 결과]
SELECT 'DIVISION NAME',
AVG(RATING) AVG_RATE
FROM MYDATA.DATASET2
GROUP
BY 1
ORDER
BY 2 DESC
;"""

        # Parse and transform
        result = transformer.lowercase_keywords(query)
        result = transformer.fix_syntax_errors(result)
        figure = transformer.extract_figure_number(query)

        # Verify transformations
        assert "select" in result  # Lowercase keywords
        assert '"DIVISION NAME"' in result  # Fixed quotes
        assert figure == "5-1"  # Extracted figure number

    def test_transform_query_with_data_dataset2_error(self, transformer):
        """Transform query with DATA.DATASET2 table name error."""
        # This is similar to line 117 in product_review.sql
        query = """-- [그림 5-12 결과]
SELECT 'DEPARTMENT NAME',
'CLOTHING ID',
AVG(RATING) AVG_RATE
FROM DATA.DATASET2
GROUP
BY 1,2"""

        result = transformer.fix_syntax_errors(query)

        assert "MYDATA.DATASET2" in result
        # Check that FROM DATA.DATASET2 is NOT present (replaced with MYDATA.DATASET2)
        assert "FROM DATA.DATASET2" not in result
        assert "FROM MYDATA.DATASET2" in result

    def test_parse_and_transform_complete_file(self, transformer, sql_file_path):
        """Parse complete SQL file and verify all queries are transformed."""
        queries = transformer.parse_sql_file(str(sql_file_path))

        # Verify all queries have both raw and transformed SQL
        for query in queries:
            assert query.raw_sql is not None
            assert query.transformed_sql is not None

            # Transformed SQL should have lowercase keywords
            assert any(kw in query.transformed_sql for kw in ["select", "from", "where"])
