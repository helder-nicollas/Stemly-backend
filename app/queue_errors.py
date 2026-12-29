class QueueUnavailableError(Exception):
    """O Redis não respondeu, então o pedido não entrou na fila."""
