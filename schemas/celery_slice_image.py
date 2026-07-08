from utils.model_pydantic import pydantic_model_creator
from models import TasksInfo
from pydantic import BaseModel, Field
from schemas import BaseListQueryModel
from fastapi import Query
from typing import List, Optional


TasksInfoOut = pydantic_model_creator(
    TasksInfo,
    name="TasksInfoOut",
    exclude_backward_relations=False
)

TasksInfoCreateBase = pydantic_model_creator(
    TasksInfo,
    name="TasksInfoCreateBase",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,
)

TasksInfoUpdate = pydantic_model_creator(
    TasksInfo,
    name="TasksInfoUpdate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,
)


class UpdateStatusForResultInfoBase(BaseModel):
    task_id: int = Field(default=None, description='任务被执行的状态')
    status: Optional[str] = Field(default=None, description='任务被执行的状态')
    coskey: Optional[str] = Field(default=None, description='任务识别完成后的')


class AllTasksObjectQuery(BaseListQueryModel):
    def __init__(
            self,
            limit: Optional[int] = Query(default=None),
            skip: int = Query(default=0),
            pdf_name: Optional[str] = Query(default=None, description='pdf名称'),
            coskey: Optional[str] = Query(default=None, description='资源类型'),
            status: Optional[str] = Query(default=None, description='角色')
    ):
        self.pdf_name = pdf_name
        self.coskey = coskey
        self.status = status
        super().__init__(
            limit=limit,
            skip=skip,
        )