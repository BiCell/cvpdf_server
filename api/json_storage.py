from typing import cast
from utils.base import ignore_none
from fastapi import APIRouter, Depends
from core.auth.base import get_current_active_user
from core.response import ResultResponse, ListResult
from models import AdminUser, JsonUsedRecord
from schemas import JsonUsedRecordOut, JsonCreateInfoBase, GetAllJsonBoxWithQuery


json_operate_router = APIRouter(
  prefix="/save_json",
  tags=["画框json保存"],
  dependencies=[Depends(get_current_active_user)]
)


@json_operate_router.post(
    "-save-json",
    summary='save json drawed json',
    name='save json drawed json',
    response_model=ResultResponse[dict]
)
async def json_box_storage(params: JsonCreateInfoBase,
                           current_user: AdminUser = Depends(get_current_active_user),
                           ) -> ResultResponse[dict]:
    username = current_user.username
    json_name, web_json, channel, boxs_coor = params.json_name, params.rows, params.channel, params.boxs_coor
    info = params.dict()
    info["create_by"] = username
    # 将画完框后发回的json文件，保存到这张表里
    orm = await JsonUsedRecord.create(**info)
    return ResultResponse[dict](message="缓存成功", result=info)


@json_operate_router.get(
  "-select-json",
  summary='select the json box for pdf',
  name='select the json box for pdf',
  response_model=ResultResponse[ListResult[JsonUsedRecordOut]]
)
async def json_select_for_pdf(query_params: GetAllJsonBoxWithQuery = Depends(),
                              current_user: AdminUser = Depends(get_current_active_user),
                              ) -> ResultResponse[ListResult[JsonUsedRecordOut]]:
    username = current_user.username
    skip, limit = query_params.skip, query_params.limit
    json_id, json_name, rows, channel = \
        query_params.json_id, query_params.json_name, query_params.rows, query_params.channel
    query = JsonUsedRecord.filter(
        is_deleted=False,
        **ignore_none(
            id=json_id[0],
            json_name=json_name[0],
            rows=rows[0],
            channel=channel
        )
    ).all()
    all_count = await query.count()
    query = query.all().order_by('-update_time').offset(cast(int, skip))
    if limit:
        query = query.limit(limit)
    data = await JsonUsedRecordOut.from_queryset(query)
    return ResultResponse[ListResult[JsonUsedRecordOut]](
        result=ListResult[JsonUsedRecordOut](
            all_count=all_count,
            data=data
        )
    )



# @json_operate_router.get(
#   "-take_all-json",
#   summary='take all json box for pdf',
#   name='take all json box for pdf',
#   response_model=ResultResponse[ListResult[JsonUsedRecordOut]]
# )
# async def json_select_for_pdf(query_params: GetAllJsonBoxWithQuery = Depends(),
#                               current_user: AdminUser = Depends(get_current_active_user),
#                               ) -> ResultResponse[ListResult[JsonUsedRecordOut]]:
#     username = current_user.username
#     skip, limit = query_params.skip, query_params.limit
#     json_id, json_name, rows, channel = query_params.json_id, query_params.json_name, query_params.rows, query_params.channel
#     query = JsonUsedRecord.filter(
#         is_deleted=False,
#         **ignore_none(
#             id=json_id,
#             json_name=json_name,
#             rows=rows,
#             channel=channel
#         )
#     )
#     all_count = await query.count()
#     query = query.all().order_by('-update_time').offset(cast(int, skip))
#     if limit:
#         query = query.limit(limit)
#     data = await JsonUsedRecordOut.from_queryset(query)
#     return ResultResponse[ListResult[JsonUsedRecordOut]](
#         result=ListResult[JsonUsedRecordOut](
#             all_count=all_count,
#             data=data
#         )
#     )
