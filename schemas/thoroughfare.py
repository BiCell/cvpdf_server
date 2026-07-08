from typing import List

from pydantic import Field

from models import ThoroughfareTable, CaseExample, RunHistory

from utils.model_pydantic import pydantic_model_creator

ThoroughfareTableOut = pydantic_model_creator(
    ThoroughfareTable,
    name="ThoroughfareTableOut",
    # max_depth=3,  # 表示深度，假设A关联B，B关联C，C关联D，设置max_depth=3表示最多关联三层
    exclude_backward_relations=False  # 反向关联关系数据获取，默认为True，不显示反向关联（子集数据）的数据，False为显示
)

ThoroughfareTableCreateBase = pydantic_model_creator(
    ThoroughfareTable,
    name="ThoroughfareTableCreate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,  # 正向关联关系数据获取，默认为False，不显示正向关联（父级数据）的数据，True为显示
    # exclude_backward_relations=False
)

ThoroughfareTableUpdate = pydantic_model_creator(
    ThoroughfareTable,
    name="ThoroughfareTableUpdate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
        # 'pid'
    ),
    exclude_relations=True,
    # exclude_backward_relations=False
)


CaseExampleOut = pydantic_model_creator(
    CaseExample,
    name="CaseExampleOut",
    # max_depth=3,  # 表示深度，假设A关联B，B关联C，C关联D，设置max_depth=3表示最多关联三层
    exclude_backward_relations=False  # 反向关联关系数据获取，默认为True，不显示反向关联（子集数据）的数据，False为显示
)

CaseExampleCreateBase = pydantic_model_creator(
    CaseExample,
    name="CaseExampleCreate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,  # 正向关联关系数据获取，默认为False，不显示正向关联（父级数据）的数据，True为显示
    # exclude_backward_relations=False
)

CaseExampleUpdate = pydantic_model_creator(
    CaseExample,
    name="CaseExampleUpdate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
        # 'pid'
    ),
    exclude_relations=True,
    # exclude_backward_relations=False
)


RunHistoryOut = pydantic_model_creator(
    RunHistory,
    name="RunHistoryOut",
    # max_depth=3,  # 表示深度，假设A关联B，B关联C，C关联D，设置max_depth=3表示最多关联三层
    exclude_backward_relations=False  # 反向关联关系数据获取，默认为True，不显示反向关联（子集数据）的数据，False为显示
)

RunHistoryCreateBase = pydantic_model_creator(
    RunHistory,
    name="RunHistoryCreate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
    ),
    exclude_relations=True,  # 正向关联关系数据获取，默认为False，不显示正向关联（父级数据）的数据，True为显示
    # exclude_backward_relations=False
)

RunHistoryUpdate = pydantic_model_creator(
    RunHistory,
    name="RunHistoryUpdate",
    exclude=(
        'id', 'create_time', 'update_time', 'create_by', 'update_by', 'is_deleted', 'uuid'
        # 'pid'
    ),
    exclude_relations=True,
    # exclude_backward_relations=False
)
