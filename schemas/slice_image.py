from utils.model_pydantic import pydantic_model_creator
from models import JsonUsedRecord
from pydantic import BaseModel, Field
from schemas import BaseListQueryModel
from fastapi import Query
from typing import List, Optional


class Channel1InputParamInfoBase(BaseModel):
    # json_name: str = Field(..., description='对画框json的命名')
    # rows: str = Field(..., description='对应的表头行数')
    # channel: str = Field(..., description='对应的通道类型')
    # boxs_coor: list = Field(..., description='传入的json')

    json_save_id: Optional[int] = Field(default=None, description='缓存在数据库的box预存id')
    web_json: Optional[list] = Field(default=None, description='前端画直接画的box材料')
    p_coskey: str = Field(default=None, description='文件上传的coskey')
    rows: Optional[int] = Field(default=1, description='表头的行数')
    local_path: str = Field(default=None, description='当前传的文件在本地的唯一路径')



class Channel2InputParamInfoBase(BaseModel):
    # json_name: str = Field(..., description='对画框json的命名')
    # rows: str = Field(..., description='对应的表头行数')
    # channel: str = Field(..., description='对应的通道类型')
    # boxs_coor: list = Field(..., description='传入的json')

    json_save_id: Optional[int] = Field(default=None, description='缓存在数据库的box预存id')
    web_json: Optional[list] = Field(default=None, description='前端画直接画的box材料')
    p_coskey: str = Field(default=None, description='文件上传的coskey')
    rows: Optional[int] = Field(default=2, description='表头的行数,默认为2')
    local_path: str = Field(default=None, description='当前传的文件在本地的唯一路径')


class Channel3InputParamInfoBase(BaseModel):
    # json_name: str = Field(..., description='对画框json的命名')
    # rows: str = Field(..., description='对应的表头行数')
    # channel: str = Field(..., description='对应的通道类型')
    # boxs_coor: list = Field(..., description='传入的json')

    json_save_id: Optional[int] = Field(default=None, description='缓存在数据库的box预存id')
    web_json: Optional[list] = Field(default=None, description='前端画直接画的box材料')
    p_coskey: str = Field(default=None, description='文件上传的coskey')
    rows: Optional[int] = Field(default=2, description='表头的行数,默认为2')
    local_path: str = Field(default=None, description='当前传的文件在本地的唯一路径')
