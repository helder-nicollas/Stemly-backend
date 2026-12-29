import hashlib


def hash_token(token: str) -> str:
    # O token é aleatório e longo, impossível de adivinhar. Por isso basta o SHA-256,
    # sem um hash lento como o das senhas.
    return hashlib.sha256(token.encode()).hexdigest()
