from utils.model_pydantic import pydantic_model_creator
from models import JsonUsedRecord
from pydantic import BaseModel, Field
from schemas import BaseListQueryModel
from fastapi import Query
from typing import List, Optional

JsonUsedRecordOut = pydantic_model_creator(
    JsonUsedRecord,
    name="JsonUsedRecordOut",
    # max_depth=3,  # 表示深度，假设A关联B，B关联C，C关联D，设置max_depth=3表示最多关联三层
    exclude_backward_relations=False  # 反向关联关系数据获取，默认为True，不显示反向关联（子集数据）的数据，False为显示
)

JsonUsedRecordCreateBase = pydantic_model_creator(
    JsonUsedRecord,
    name="JsonUsedRecordCreateBase",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,  # 正向关联关系数据获取，默认为False，不显示正向关联（父级数据）的数据，True为显示
    # exclude_backward_relations=False
)

JsonUsedRecordUpdate = pydantic_model_creator(
    JsonUsedRecord,
    name="JsonUsedRecordUpdate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,
    # exclude_backward_relations=False
)


class JsonCreateInfoBase(BaseModel):
    json_name: str = Field(..., description='对画框json的命名')
    rows: str = Field(..., description='对应的表头行数')
    channel: str = Field(..., description='对应的通道类型')
    boxs_coor: list = Field(..., description='传入的json')
    p_coskey: str = Field(..., description='pdf文件上传的coskey')
    local_path: str = Field(..., description='当前次对应的本地图片路径')


class GetAllJsonBoxWithQuery(BaseListQueryModel):
    def __init__(
            self,
            limit: Optional[int] = Query(default=None),
            skip: int = Query(default=0),
            json_id: Optional[int] = Query(default=None, description='存储在数据库的id'),
            json_name: Optional[str] = Query(default=None, description='存储时的命名'),
            rows: Optional[int] = Query(default=None, description='表头行数'),
            channel: Optional[str] = Query(default=None, description='通道数')
    ):
        self.json_id = json_id,
        self.json_name = json_name,
        self.rows = rows,
        self.channel = channel
        super().__init__(
            limit=limit,
            skip=skip,
        )
