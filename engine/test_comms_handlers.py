"""Tests for comms_handlers.py — command handling + background listener split from comms.py."""
from unittest.mock import patch, MagicMock
import comms_handlers


def test_comms_handlers_importable():
    """comms_handlers module exists and is importable."""
    assert hasattr(comms_handlers, '_handle_command')
    assert hasattr(comms_handlers, 'start_listener')
    assert hasattr(comms_handlers, '_background_listener')


def test_comms_handlers_under_300_lines():
    """comms_handlers.py must stay under the 300-line hard rule."""
    import inspect, pathlib
    src = pathlib.Path(inspect.getfile(comms_handlers))
    line_count = len(src.read_text().splitlines())
    assert line_count <= 300, f"comms_handlers.py is {line_count} lines (max 300)"


def test_comms_under_300_lines():
    """comms.py must stay under 300 lines after the split."""
    import inspect, pathlib, comms
    src = pathlib.Path(inspect.getfile(comms))
    line_count = len(src.read_text().splitlines())
    assert line_count <= 300, f"comms.py is {line_count} lines (max 300)"


def test_handle_command_pause():
    """_handle_command('/pause') calls set_paused(True)."""
    mock_comms = MagicMock()
    with patch.object(comms_handlers, '_get_comms', return_value=mock_comms):
        comms_handlers._handle_command("/pause")
    mock_comms.set_paused.assert_called_once_with(True)
    mock_comms._send.assert_called_once()


def test_handle_command_resume():
    """_handle_command('/resume') calls set_paused(False)."""
    mock_comms = MagicMock()
    with patch.object(comms_handlers, '_get_comms', return_value=mock_comms):
        comms_handlers._handle_command("/resume")
    mock_comms.set_paused.assert_called_once_with(False)
    mock_comms._send.assert_called_once()


def test_handle_command_help():
    """_handle_command('/help') sends help text."""
    mock_comms = MagicMock()
    with patch.object(comms_handlers, '_get_comms', return_value=mock_comms):
        comms_handlers._handle_command("/help")
    sent_text = mock_comms._send.call_args[0][0]
    assert "Commands" in sent_text


def test_handle_command_unknown():
    """_handle_command with unknown command sends error."""
    mock_comms = MagicMock()
    with patch.object(comms_handlers, '_get_comms', return_value=mock_comms):
        comms_handlers._handle_command("/foobar")
    sent_text = mock_comms._send.call_args[0][0]
    assert "Unknown" in sent_text


def test_backward_compat_reexports():
    """comms.py re-exports _handle_command, start_listener for backward compat."""
    import comms
    assert hasattr(comms, '_handle_command')
    assert hasattr(comms, 'start_listener')
    assert comms._handle_command is comms_handlers._handle_command
    assert comms.start_listener is comms_handlers.start_listener
