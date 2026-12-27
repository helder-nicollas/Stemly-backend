from functools import lru_cache

from app.config import S3Settings, Settings
from app.music_storage.local_music_storage import LocalMusicStorage
from app.music_storage.s3_music_storage import S3MusicStorage


# Um só para o processo inteiro, porque criar a conexão com o S3 é lento.
@lru_cache
def get_music_storage() -> LocalMusicStorage | S3MusicStorage:
    if Settings().music_storage == "s3":
        return S3MusicStorage(S3Settings())
    return LocalMusicStorage()
