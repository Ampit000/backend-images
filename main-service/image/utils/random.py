import string
import secrets


def get_random_id() -> str:
    a = string.ascii_letters + string.digits
    id_16 = ''.join(secrets.choice(a) for i in range(16))
    return id_16

def get_random_id_minio() -> str:
    a = string.ascii_lowercase + string.digits
    id_16 = ''.join(secrets.choice(a) for i in range(16))
    return id_16