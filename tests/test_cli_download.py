import os
import sys
import pytest
from unittest.mock import patch, MagicMock, mock_open
from src.cli import main

@patch('src.cli.requests.get')
@patch('src.cli.export_asset')
@patch('os.getenv')
def test_download_command_streams_content(mock_getenv, mock_export_asset, mock_requests_get):
    # Setup mocks
    mock_getenv.return_value = "fake_token"

    # Mock export_asset response
    mock_export_asset.return_value = {
        'url': 'http://example.com/asset.png',
        'node_id': '1:2',
        'format': 'png'
    }

    # Mock response object with streaming content
    mock_response = MagicMock()
    mock_response.iter_content.return_value = [b'chunk1', b'chunk2', b'chunk3']
    mock_response.status_code = 200
    mock_requests_get.return_value.__enter__.return_value = mock_response

    # Mock open
    m_open = mock_open()

    # Run the command
    with patch('builtins.open', m_open):
        with patch('sys.argv', ['cli.py', 'download', 'file_key', '1:2', '--output', 'test_output.png']):
            main()

    # Verify export_asset was called
    mock_export_asset.assert_called_with('file_key', '1:2', format='svg', figma_token='fake_token')

    # Verify requests.get was called with stream=True
    mock_requests_get.assert_called_with('http://example.com/asset.png', stream=True)

    # Verify iter_content was called
    mock_response.iter_content.assert_called_with(chunk_size=8192)

    # Verify file writing happened in chunks
    handle = m_open()
    handle.write.assert_any_call(b'chunk1')
    handle.write.assert_any_call(b'chunk2')
    handle.write.assert_any_call(b'chunk3')
