def greet(name: str) -> str:
    """Return a greeting for the given name."""
    if not name or not name.strip():
        return "Hello from SDP!"
    return f"Hello, {name.strip()}!"
