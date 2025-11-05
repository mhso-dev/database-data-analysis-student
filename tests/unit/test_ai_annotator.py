# @TEST:AI-001
"""
Unit tests for AI-powered annotation generation.

Tests cover:
- Query comment generation (3-line format)
- Section description generation
- API error handling
- Prompt template validation
- Cost optimization strategies

@SPEC:NOTION-002-FR-004, FR-006 → @TEST:AI-001 → @CODE:AI-001
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from notion_tutorial.ai_annotator import AIAnnotator


class TestAIAnnotatorInitialization:
    """Test AIAnnotator initialization"""

    def test_init_with_valid_api_key(self):
        """Should initialize with valid API key"""
        annotator = AIAnnotator(api_key="sk-ant-test-key")
        assert annotator.api_key == "sk-ant-test-key"
        assert hasattr(annotator, 'client')

    def test_init_requires_api_key(self):
        """Should require API key parameter"""
        with pytest.raises(TypeError):
            AIAnnotator()


class TestQueryCommentGeneration:
    """Test 3-line comment generation for SQL queries"""

    @pytest.fixture
    def annotator(self):
        """Create AIAnnotator instance with mock API key"""
        return AIAnnotator(api_key="sk-ant-test-key")

    @pytest.fixture
    def sample_query(self):
        """Sample SQL query for testing"""
        return """
        SELECT `Department Name`, AVG(Rating) as avg_rating
        FROM dataset2
        GROUP BY 1
        ORDER BY avg_rating DESC
        """

    @pytest.fixture
    def dataset_info(self):
        """Sample dataset information"""
        return {
            "name": "dataset2.csv",
            "columns": [
                "Clothing ID", "Age", "Title", "Review Text", "Rating",
                "Recommended IND", "Positive Feedback Count",
                "Division Name", "Department Name", "Class Name"
            ],
            "description": "Product review dataset with ratings and feedback"
        }

    @patch('anthropic.Anthropic')
    def test_generate_query_comment_returns_dict(self, mock_anthropic, annotator, sample_query, dataset_info):
        """Should return dictionary with purpose, result, and note keys"""
        # Setup mock response
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="""
        목적: 부서(Department)별 평균 평점을 분석하기 위한 쿼리
        결과: 각 부서의 평균 평점을 높은 순으로 정렬하여 확인할 수 있음
        참고: GROUP BY 1은 SELECT 절의 첫 번째 컬럼을 의미함
        """)]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        result = annotator.generate_query_comment(sample_query, dataset_info)

        assert isinstance(result, dict)
        assert 'purpose' in result
        assert 'result' in result
        assert 'note' in result

    @patch('anthropic.Anthropic')
    def test_comment_format_validation(self, mock_anthropic, annotator, sample_query, dataset_info):
        """Should generate comments in correct 3-line format"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="""
        목적: 부서(Department)별 평균 평점을 분석하기 위한 쿼리
        결과: 각 부서의 평균 평점을 높은 순으로 정렬하여 확인할 수 있음
        참고: GROUP BY 1은 SELECT 절의 첫 번째 컬럼을 의미함
        """)]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        result = annotator.generate_query_comment(sample_query, dataset_info)

        # Validate format
        assert result['purpose'].startswith('부서(Department)별')
        assert '분석하기 위한 쿼리' in result['purpose']
        assert result['result'].startswith('각 부서의')
        assert '확인할 수 있음' in result['result']
        assert 'GROUP BY 1' in result['note']

    @patch('anthropic.Anthropic')
    def test_comment_non_empty(self, mock_anthropic, annotator, sample_query, dataset_info):
        """Should generate non-empty comments"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="""
        목적: 부서별 평균 평점 분석 쿼리
        결과: 부서별 평균 평점 확인 가능
        참고: GROUP BY 사용법 참고
        """)]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        result = annotator.generate_query_comment(sample_query, dataset_info)

        assert len(result['purpose']) > 0
        assert len(result['result']) > 0
        assert len(result['note']) > 0


class TestSectionDescriptionGeneration:
    """Test section overview description generation"""

    @pytest.fixture
    def annotator(self):
        """Create AIAnnotator instance"""
        return AIAnnotator(api_key="sk-ant-test-key")

    @patch('anthropic.Anthropic')
    def test_generate_section_description(self, mock_anthropic, annotator):
        """Should generate section description"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="""
        이 섹션에서는 SQL의 기본 집계 함수(COUNT, AVG, SUM)를 학습합니다.
        실제 제품 리뷰 데이터를 활용하여 부서별, 연령대별 통계를 분석하는 방법을 익힙니다.
        """)]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        result = annotator.generate_section_description(
            section_title="기본 집계 함수",
            query_count=5,
            concepts=["COUNT", "AVG", "SUM", "GROUP BY"]
        )

        assert isinstance(result, str)
        assert len(result) > 0
        assert '집계 함수' in result

    @patch('anthropic.Anthropic')
    def test_section_description_includes_concepts(self, mock_anthropic, annotator):
        """Should include SQL concepts in description"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="""
        JOIN과 서브쿼리를 활용한 복잡한 데이터 분석 기법을 학습합니다.
        여러 테이블을 연결하고 중첩 쿼리를 작성하는 방법을 익힙니다.
        """)]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        result = annotator.generate_section_description(
            section_title="고급 쿼리",
            query_count=3,
            concepts=["JOIN", "서브쿼리", "IN"]
        )

        assert 'JOIN' in result or '서브쿼리' in result


class TestAPIErrorHandling:
    """Test API error handling and resilience"""

    @pytest.fixture
    def annotator(self):
        """Create AIAnnotator instance"""
        return AIAnnotator(api_key="sk-ant-test-key")

    @patch('anthropic.Anthropic')
    def test_api_authentication_error(self, mock_anthropic, annotator):
        """Should handle authentication errors gracefully"""
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = Exception("Authentication failed")
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        with pytest.raises(Exception) as exc_info:
            annotator.generate_query_comment("SELECT * FROM test", {})

        assert "Authentication failed" in str(exc_info.value)

    @patch('anthropic.Anthropic')
    def test_api_rate_limit_error(self, mock_anthropic, annotator):
        """Should handle rate limit errors"""
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = Exception("Rate limit exceeded")
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        with pytest.raises(Exception) as exc_info:
            annotator.generate_query_comment("SELECT * FROM test", {})

        assert "Rate limit" in str(exc_info.value)

    @patch('anthropic.Anthropic')
    def test_malformed_response_handling(self, mock_anthropic, annotator):
        """Should handle malformed API responses"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Invalid format without proper structure")]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        # Should still return a dict, possibly with default/fallback values
        result = annotator.generate_query_comment("SELECT * FROM test", {})
        assert isinstance(result, dict)


class TestPromptTemplate:
    """Test prompt template structure and optimization"""

    @pytest.fixture
    def annotator(self):
        """Create AIAnnotator instance"""
        return AIAnnotator(api_key="sk-ant-test-key")

    def test_build_prompt_includes_query(self, annotator):
        """Should include SQL query in prompt"""
        query = "SELECT * FROM dataset2"
        dataset_info = {"columns": ["col1", "col2"]}

        prompt = annotator._build_prompt(query, dataset_info)

        assert query in prompt

    def test_build_prompt_includes_dataset_info(self, annotator):
        """Should include dataset information in prompt"""
        query = "SELECT * FROM dataset2"
        dataset_info = {
            "name": "dataset2.csv",
            "columns": ["Rating", "Department Name"]
        }

        prompt = annotator._build_prompt(query, dataset_info)

        assert "Rating" in prompt or "Department Name" in prompt

    def test_build_prompt_includes_format_instructions(self, annotator):
        """Should include format instructions for 3-line comment"""
        query = "SELECT * FROM dataset2"
        dataset_info = {"columns": ["col1"]}

        prompt = annotator._build_prompt(query, dataset_info)

        assert "목적:" in prompt or "purpose" in prompt.lower()
        assert "결과:" in prompt or "result" in prompt.lower()
        assert "참고:" in prompt or "note" in prompt.lower()


class TestCostOptimization:
    """Test cost optimization strategies"""

    @pytest.fixture
    def annotator(self):
        """Create AIAnnotator instance"""
        return AIAnnotator(api_key="sk-ant-test-key")

    @patch('anthropic.Anthropic')
    def test_prompt_token_efficiency(self, mock_anthropic, annotator):
        """Should use efficient prompts to minimize token usage"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="목적: test\n결과: test\n참고: test")]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        query = "SELECT COUNT(*) FROM dataset2"
        dataset_info = {"columns": ["col1", "col2"]}

        annotator.generate_query_comment(query, dataset_info)

        # Verify API was called with reasonable parameters
        mock_client.messages.create.assert_called_once()
        call_args = mock_client.messages.create.call_args

        # Check max_tokens is reasonable (not excessive)
        assert call_args[1]['max_tokens'] <= 1024

    def test_caching_support(self, annotator):
        """Should support response caching for similar queries"""
        # Verify annotator has caching mechanism
        assert hasattr(annotator, '_cache') or hasattr(annotator, 'cache')

    @patch('anthropic.Anthropic')
    def test_batch_processing_support(self, mock_anthropic, annotator):
        """Should support batch processing for multiple queries"""
        # Verify annotator can process multiple queries efficiently
        assert hasattr(annotator, 'generate_batch_comments') or \
               hasattr(annotator, 'batch_generate')

    @patch('anthropic.Anthropic')
    def test_caching_effectiveness(self, mock_anthropic, annotator):
        """Should use cache for duplicate queries"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="목적: test\n결과: test\n참고: test")]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        query = "SELECT * FROM dataset2"
        dataset_info = {"columns": ["col1"]}

        # First call - should hit API
        result1 = annotator.generate_query_comment(query, dataset_info)

        # Second call with same query - should use cache
        result2 = annotator.generate_query_comment(query, dataset_info)

        # API should be called only once
        assert mock_client.messages.create.call_count == 1
        assert result1 == result2

    @patch('anthropic.Anthropic')
    def test_batch_comments_error_handling(self, mock_anthropic, annotator):
        """Should handle errors gracefully in batch processing"""
        mock_client = MagicMock()

        # First query succeeds, second fails
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="목적: success\n결과: success\n참고: success")]
        mock_client.messages.create.side_effect = [
            mock_response,
            Exception("API error")
        ]
        mock_anthropic.return_value = mock_client

        annotator.client = mock_client

        queries = [
            (1, "SELECT * FROM dataset2"),
            (2, "SELECT COUNT(*) FROM dataset2")
        ]
        dataset_info = {"columns": ["col1"]}

        results = annotator.generate_batch_comments(queries, dataset_info)

        # Should have results for both queries
        assert len(results) == 2
        # First should succeed
        assert results[0]['purpose'] == 'success'
        # Second should have error
        assert 'Error' in results[1]['purpose']
