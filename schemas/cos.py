from fastapi import Query
from .base import BaseQueryModel


class CosUrlQuery(BaseQueryModel):
    def __init__(
            self,
            key: str = Query(default=None, description='请求对象的key'),

    ):
        self.key = key
