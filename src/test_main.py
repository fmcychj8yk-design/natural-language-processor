import unittest
import os
import json
from unittest.mock import patch, MagicMock
import sys

# Mock the vertexai module before importing main
sys.modules['vertexai'] = MagicMock()
sys.modules['vertexai.generative_models'] = MagicMock()

# Set up environment variables
os.environ['GCP_PROJECT'] = 'test-project'
os.environ['GCP_REGION'] = 'us-central1'
os.environ['MODEL_ID'] = 'gemini-1.0-pro-001'


class TestProcessWithGemini(unittest.TestCase):
    """Unit tests for the natural language processor."""

    @patch('vertexai.init')
    @patch('main.GenerativeModel')
    def test_valid_message(self, mock_model, mock_init):
        """Test processing with a valid message."""
        # Import after mocking
        import main

        # Mock the Gemini response
        mock_response = MagicMock()
        mock_response.text = "```python\nprint('Hello, World!')\n```\n\nนี่คือโค้ด Python ที่ง่าย"
        
        mock_instance = MagicMock()
        mock_instance.generate_content.return_value = mock_response
        mock_model.return_value = mock_instance

        # Create a mock request
        mock_request = MagicMock()
        mock_request.get_json.return_value = {'message': 'สร้างโค้ด Python พิมพ์ Hello World'}

        # Call the function
        result, status_code, headers = main.process_with_gemini(mock_request)
        
        # Parse the result
        result_json = json.loads(result)

        # Assert
        self.assertEqual(status_code, 200)
        self.assertTrue(result_json['success'])
        self.assertEqual(result_json['user_input'], 'สร้างโค้ด Python พิมพ์ Hello World')
        self.assertIn('python', result_json['ai_response'].lower())

    @patch('vertexai.init')
    def test_missing_message(self, mock_init):
        """Test request without message key."""
        import main

        # Create a mock request without message
        mock_request = MagicMock()
        mock_request.get_json.return_value = {'invalid_key': 'value'}

        # Call the function
        result, status_code = main.process_with_gemini(mock_request)[:2]
        
        # Parse the result
        result_json = json.loads(result)

        # Assert
        self.assertEqual(status_code, 400)
        self.assertFalse(result_json['success'])
        self.assertIn('error', result_json)

    @patch('vertexai.init')
    def test_empty_request(self, mock_init):
        """Test with empty JSON request."""
        import main

        # Create a mock request with None
        mock_request = MagicMock()
        mock_request.get_json.return_value = None

        # Call the function
        result, status_code = main.process_with_gemini(mock_request)[:2]
        
        # Parse the result
        result_json = json.loads(result)

        # Assert
        self.assertEqual(status_code, 400)
        self.assertFalse(result_json['success'])


if __name__ == '__main__':
    unittest.main()
