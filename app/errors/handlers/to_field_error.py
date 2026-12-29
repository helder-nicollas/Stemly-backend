from app.errors.handlers.field_error import FieldError

VALIDATION_MESSAGES = {
    "missing": "Campo obrigatório",
    "string_too_short": "Use pelo menos {min_length} caractere(s)",
    "string_too_long": "Use no máximo {max_length} caracteres",
    "string_type": "Deve ser um texto",
    "uuid_parsing": "Id inválido",
    "float_parsing": "Deve ser um número",
    "greater_than_equal": "O mínimo é {ge:g}",
    "less_than_equal": "O máximo é {le:g}",
    "extra_forbidden": "Campo desconhecido",
    "json_invalid": "JSON inválido",
}


def to_field_error(item: dict) -> FieldError:
    # "loc" é o caminho até o campo, como ("body", "email").
    origin, *path = item["loc"]
    field = ".".join(str(part) for part in path)
    if item["type"] == "json_invalid" or not field:
        field = origin
    if item["type"] == "value_error" and field == "email":
        return FieldError(field=field, message="E-mail inválido")
    message = VALIDATION_MESSAGES.get(item["type"], "Valor inválido")
    return FieldError(field=field, message=message.format(**item.get("ctx", {})))
