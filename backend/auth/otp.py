import random
import string
from datetime import datetime, timedelta


def generate_otp(length: int = 6) -> str:

    return ''.join(random.choices(string.digits, k=length))


def generate_reset_token(length: int = 32) -> str:

    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
