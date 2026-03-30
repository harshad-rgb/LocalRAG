import pytest
from unittest.mock import patch, MagicMock
from app.services.bitnet_interface import BitNetInterface


@pytest.fixture
def bitnet_interface():
    return BitNetInterface(
        model_path="models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf",
        binary_path="build/bin/Release/llama-simple.exe"
    )


def test_generate_answer(bitnet_interface):
    """Test answer generation with mocked subprocess."""
    with patch('subprocess.run') as mock_run:
        # Mock subprocess output
        mock_process = MagicMock()
        mock_process.stdout = "This is a test answer."
        mock_run.return_value = mock_process

        answer = bitnet_interface.generate_answer(
            question="What is Python?",
            context="Python is a programming language."
        )

        assert answer is not None
        assert isinstance(answer, str)
        assert len(answer) > 0


def test_format_prompt(bitnet_interface):
    """Test prompt formatting."""
    question = "What is AI?"
    context = "AI stands for Artificial Intelligence."

    prompt = bitnet_interface._format_prompt(question, context)

    assert question in prompt
    assert context in prompt
    assert isinstance(prompt, str)


def test_valid_initialization(bitnet_interface):
    """Test that interface initializes with valid paths."""
    assert bitnet_interface.model_path is not None
    assert bitnet_interface.binary_path is not None
