# @CODE:AI-001
"""
AI-powered annotation generation using Claude API.

This module handles automated comment and explanation generation
for SQL queries using Anthropic's Claude API.

@SPEC:NOTION-002-FR-004, FR-006 → @TEST:AI-001 → @CODE:AI-001
"""

import re
from typing import Dict, Optional, List
import anthropic


class AIAnnotator:
    """
    AI-powered SQL query annotator using Claude API.

    Features:
    - 3-line comment generation (목적 + 결과 + 참고)
    - Section description generation
    - Educational explanation generation
    - Cost optimization through caching and efficient prompts
    """

    # Prompt templates for cost optimization
    QUERY_COMMENT_TEMPLATE = """다음 SQL 쿼리에 대해 3줄 형식의 주석을 작성해주세요.

쿼리:
{query}

데이터셋 정보:
- 파일: {dataset_name}
- 컬럼: {columns}

응답 형식 (정확히 다음 형식을 따라주세요):
목적: [이 쿼리가 무엇을 분석하기 위한 것인지 한 문장으로]
결과: [이 쿼리 결과로 무엇을 확인할 수 있는지 한 문장으로]
참고: [SQL 문법이나 주의사항 한 문장으로]
"""

    SECTION_DESCRIPTION_TEMPLATE = """다음 SQL 섹션에 대한 설명을 2-3문장으로 작성해주세요.

섹션 정보:
- 제목: {section_title}
- 쿼리 개수: {query_count}개
- 학습 개념: {concepts}

이 섹션이 다루는 SQL 개념과 학습 목표를 교육적으로 설명해주세요.
"""

    def __init__(self, api_key: str):
        """
        Initialize AI annotator with Anthropic API key.

        Args:
            api_key: Anthropic API key (starts with 'sk-ant-')

        @SPEC:NOTION-002-FR-004
        """
        self.api_key = api_key
        self.client = anthropic.Anthropic(api_key=api_key)
        self._cache: Dict[str, Dict[str, str]] = {}

    def generate_query_comment(
        self, query: str, dataset_info: Dict[str, any]
    ) -> Dict[str, str]:
        """
        Generate 3-line comment for SQL query.

        Args:
            query: SQL query string
            dataset_info: Dataset metadata (columns, description)

        Returns:
            Dictionary with 'purpose', 'result', and 'note' keys

        @SPEC:NOTION-002-FR-004
        """
        # Check cache first
        cache_key = self._get_cache_key(query)
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Build optimized prompt
        prompt = self._build_prompt(query, dataset_info)

        try:
            # Call Claude API
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=512,  # Optimized for 3-line comments
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse response
            response_text = message.content[0].text
            result = self._parse_response(response_text)

            # Cache result
            self._cache[cache_key] = result

            return result

        except Exception as e:
            # Re-raise with context
            raise Exception(f"Failed to generate comment: {str(e)}")

    def generate_section_description(
        self, section_title: str, query_count: int, concepts: List[str]
    ) -> str:
        """
        Generate educational description for a section.

        Args:
            section_title: Section title
            query_count: Number of queries in section
            concepts: List of SQL concepts covered

        Returns:
            Section description text (2-3 sentences)

        @SPEC:NOTION-002-FR-006
        """
        # Build prompt
        prompt = self.SECTION_DESCRIPTION_TEMPLATE.format(
            section_title=section_title,
            query_count=query_count,
            concepts=", ".join(concepts)
        )

        try:
            # Call Claude API
            message = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=256,  # Optimized for section descriptions
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            return message.content[0].text.strip()

        except Exception as e:
            raise Exception(f"Failed to generate section description: {str(e)}")

    def generate_batch_comments(
        self, queries: List[tuple], dataset_info: Dict[str, any]
    ) -> List[Dict[str, str]]:
        """
        Generate comments for multiple queries efficiently.

        Args:
            queries: List of (query_id, query_string) tuples
            dataset_info: Dataset metadata

        Returns:
            List of comment dictionaries

        Note: This method processes queries sequentially but with caching
        """
        results = []
        for query_id, query in queries:
            try:
                comment = self.generate_query_comment(query, dataset_info)
                results.append(comment)
            except Exception as e:
                # Continue processing other queries
                results.append({
                    'purpose': f'Error: {str(e)}',
                    'result': '',
                    'note': ''
                })
        return results

    def _build_prompt(self, query: str, dataset_info: Dict[str, any]) -> str:
        """
        Build optimized prompt template.

        Args:
            query: SQL query string
            dataset_info: Dataset information

        Returns:
            Formatted prompt string
        """
        dataset_name = dataset_info.get('name', 'dataset.csv')
        columns = ', '.join(dataset_info.get('columns', []))

        return self.QUERY_COMMENT_TEMPLATE.format(
            query=query.strip(),
            dataset_name=dataset_name,
            columns=columns
        )

    def _parse_response(self, response: str) -> Dict[str, str]:
        """
        Parse Claude API response to extract structured comment.

        Args:
            response: API response text

        Returns:
            Dictionary with 'purpose', 'result', 'note' keys
        """
        # Initialize result
        result = {
            'purpose': '',
            'result': '',
            'note': ''
        }

        # Parse using regex to handle variations
        purpose_match = re.search(r'목적:\s*(.+?)(?=\n|결과:|$)', response, re.DOTALL)
        result_match = re.search(r'결과:\s*(.+?)(?=\n|참고:|$)', response, re.DOTALL)
        note_match = re.search(r'참고:\s*(.+?)(?=\n|$)', response, re.DOTALL)

        if purpose_match:
            result['purpose'] = purpose_match.group(1).strip()
        if result_match:
            result['result'] = result_match.group(1).strip()
        if note_match:
            result['note'] = note_match.group(1).strip()

        return result

    def _get_cache_key(self, query: str) -> str:
        """
        Generate cache key for query.

        Args:
            query: SQL query string

        Returns:
            Cache key (normalized query)
        """
        # Normalize query for caching (remove extra whitespace)
        normalized = ' '.join(query.strip().split())
        return normalized
