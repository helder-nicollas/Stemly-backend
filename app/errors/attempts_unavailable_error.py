class AttemptsUnavailableError(Exception):
    """O Redis não respondeu, então não dá para contar as tentativas."""
