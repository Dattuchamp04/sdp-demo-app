from utils import greet

def test_greet_with_name():
    assert greet("Sridatta") == "Hello, Sridatta!"

def test_greet_strips_whitespace():
    assert greet("  Aura  ") == "Hello, Aura!"

def test_greet_empty_falls_back():
    assert greet("") == "Hello from SDP!"
