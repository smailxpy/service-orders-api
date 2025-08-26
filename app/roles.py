
from enum import Enum

class Role(str, Enum):
    client = "client"
    worker = "worker"
    admin = "admin"
