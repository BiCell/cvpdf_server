from typing import Dict, TypeVar, Optional, Sequence

from fastapi.params import Depends
from tortoise.contrib.pydantic.base import PydanticModel

PAGINATION = Dict[str, Optional[int]]
PYDANTIC_SCHEMA = PydanticModel

T = TypeVar("T", bound=PydanticModel)
DEPENDENCIES = Optional[Sequence[Depends]]
