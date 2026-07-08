import sqlparse
from fastapi import APIRouter, Depends
from core.auth.base import get_current_active_user
from core.response import ResultResponse, ListResult
import os
from models import AdminUser, JsonUsedRecord, TasksInfo, ResultGetTasks
from schemas import Channel1InputParamInfoBase, Channel2InputParamInfoBase, Channel3InputParamInfoBase,\
                    AllTasksObjectQuery, TasksInfoOut, UpdateStatusForResultInfoBase
from celery_tasks.task_channel import handle_row_and_box_task, handle_col_adaptive_row_task, adaptive_row_and_col_task
from typing import cast, List
from utils.base import ignore_none
from utils.fastapi_crudrouter.core import NOT_FOUND
from sqlalchemy.exc import IntegrityError
from asyncpg import ForeignKeyViolationError



current_path = os.getcwd()
# pdf_path = f"{current_path}//pdfs//output.pdf"  # 替换为实际的输出路径
# output_folder = f"{current_path}//api/output_images//"  # 图片输出文件夹路径
# runs_folder = f"{current_path}//api//runs//"  # 识别的切割的图片文件夹

celery_slice_image_router = APIRouter(
  prefix="/celery-ocr",
  tags=["celery任务调度图片识别"],
  dependencies=[Depends(get_current_active_user)],
)

@celery_slice_image_router.post(
  "-celery_handle_row_and_box_1",
  summary='celery channel 1 recognition pages handle row and box',
  name='celery channel 1 recognition pages handle row and box',
  response_model=ResultResponse[dict]
)
async def celery_handle_row_and_box(# json_save_id: Optional[int] = None,
                                    # web_json: Optional[list] = None,
                                    # p_coskey: str = None,
                                    # rows: Optional[int] = 1,
                                    param: Channel1InputParamInfoBase,
                                    current_user: AdminUser = Depends(get_current_active_user)
                                    ) -> ResultResponse[dict]:
    json_save_id, web_json, p_coskey, rows, local_path = param.json_save_id, param.web_json, param.p_coskey, param.rows, param.local_path

    current_user = current_user.username
    # 有json_save_id则用存储的json格式完成
    if json_save_id is not None:
        save_info = await JsonUsedRecord.filter(id=json_save_id).first()
        web_json = save_info.boxs_coor
        rows = save_info.rows
        p_coskey = save_info.p_coskey
        local_path = save_info.local_path

    pdf_name = file_name = p_coskey.split("liusang_")[-1][:-4]
    # 创建任务记录
    tasks_orm = await TasksInfo.create(pdf_name=pdf_name, status="识别中", coskey="")

    # 创建任务并放入任务队列
    result = handle_row_and_box_task.delay(tasks_orm.id, local_path, web_json, p_coskey, rows, current_user)


    # 将任务id与结果id进行关联存储
    relation = await ResultGetTasks.create(task_id=tasks_orm.id, result_id=result.id, status="waiting")

    return ResultResponse[dict](code="200", result={"status": "任务创建成功"})


@celery_slice_image_router.post(
  "-celery_handle_col_adapt_row_2",
  summary='celery channel 2 recognition handle col adaptive row',
  name='celery channel 2 recognition handle col adaptive row',
  response_model=ResultResponse[dict]
)
async def celery_handle_col_adaptive_row(# json_save_id: Optional[int] = None,
                                         # web_json: Optional[list] = None,
                                         # p_coskey: str = None,
                                         # rows: int = 2,
                                         param: Channel2InputParamInfoBase,
                                         current_user: AdminUser = Depends(get_current_active_user)
                                         ) -> ResultResponse[dict]:
    json_save_id, web_json, p_coskey, rows, local_path = param.json_save_id, param.web_json, param.p_coskey, param.rows, param.local_path

    current_user = current_user.username
    # 有json_save_id则用存储的json格式完成
    if json_save_id is not None:
        save_info = await JsonUsedRecord.filter(id=json_save_id).first()
        web_json = save_info.boxs_coor
        rows = save_info.rows
        p_coskey = save_info.p_coskey
        local_path = save_info.local_path

    pdf_name = file_name = p_coskey.split("liusang_")[-1][:-4]
    # 创建任务记录
    tasks_orm = await TasksInfo.create(pdf_name=pdf_name, status="识别中", coskey="")

    # 创建任务并放入任务队列
    result = handle_col_adaptive_row_task.delay(tasks_orm.id, local_path, web_json, p_coskey, rows, current_user)


    # 将任务id与结果id进行关联存储
    relation = await ResultGetTasks.create(task_id=tasks_orm.id, result_id=result.id, status="waiting")

    return ResultResponse[dict](code="200", result={"status": "任务创建成功"})


@celery_slice_image_router.post(
    "-celery_adapt_row_and_col_3",
    summary='celery channel 3 recognition adaptive row and col',
    name='celery channel 3 recognition adaptive row and col',
    response_model=ResultResponse[dict]
)
async def celery_adaptive_row_and_col(# json_save_id: Optional[int] = None,
                                      # web_json: Optional[list] = None,
                                      # p_coskey: str = None,
                                      # rows: int = 2,
                                      param: Channel3InputParamInfoBase,
                                      current_user: AdminUser = Depends(get_current_active_user)) -> ResultResponse[dict]:
    json_save_id, web_json, p_coskey, rows, local_path = param.json_save_id, param.web_json, param.p_coskey, param.rows, param.local_path

    current_user = current_user.username
    # 若存在缓存id，则将条件设置为数据库对应id的
    if json_save_id is not None:
        save_info = await JsonUsedRecord.filter(id=json_save_id).first()
        web_json = save_info.boxs_coor
        rows = save_info.rows
        p_coskey = save_info.p_coskey
        local_path = save_info.local_path

    pdf_name = file_name = p_coskey.split("liusang_")[-1][:-4]
    # 创建任务记录
    tasks_orm = await TasksInfo.create(pdf_name=pdf_name, status="识别中", coskey="")

    # 创建任务并放入任务队列
    result = adaptive_row_and_col_task.delay(tasks_orm.id, local_path, web_json, p_coskey, rows, current_user)


    # 将任务id与结果id进行关联存储
    relation = ResultGetTasks.create(task_id=tasks_orm.id, result_id=result.id, status="waiting")

    return ResultResponse[dict](code="200", result={"status": "任务创建成功"})

    #
    # if web_json == None and Y_id == None:
    #     return ResultResponse[dict](message="至少传一个参数", code="400")
    # text_rect_y = []
    # for item in web_json:
    #     if item["strokeStyle"] == "red":
    #         text_rect_y.append(item["coor"][0][0])
    # # 读取pdf转化得图片
    # for filename in os.listdir(output_folder):
    #   if filename.endswith('.jpg') or filename.endswith('.jpg'):  # 只处理图片文件
    #     if "last" in filename:
    #       continue
    #     image_path = os.path.join(output_folder, filename)
    #     img = cv2.imread(image_path)
    #     sp = img.shape
    #     firstname = filename.split('.')[0]
    #     rect_x = []
    #     if case == "case1":
    #       # 获取表三段式信息
    #       rect_x, exclud_last = Case1LineSplit(img)
    #       if firstname == 'page_1':
    #         # todo 处理第一页带表头信息切割
    #         # 获取文本区域切割线
    #         text_rect_x = Case1ContentSplit(img, rect_x)
    #         x, y, w, h = 0, rect_x[0], sp[1], (sp[0] - rect_x[0])
    #         img = img[y:y + h, x:x + w]
    #         my_array = np.array(text_rect_x)
    #         new_array = my_array + rect_x[1] - rect_x[0]
    #         text_rect_x = new_array.tolist()
    #       else:
    #         # 处理case1不带表头
    #         text_rect_x = Case1ContentSplit(img, rect_x)
    #         if len(rect_x) > 2:
    #           x, y, w, h = 0, rect_x[1], sp[1], rect_x[2] - rect_x[1]
    #         elif len(rect_x) == 2:
    #           x, y, w, h = 0, rect_x[0], sp[1], rect_x[1] - rect_x[0]
    #         else:
    #           return "not found content"
    #         img = img[y:y + h, x:x + w]
    #         text_rect_x.insert(0, rect_x[0])
    #     else:
    #       cropped_image, text_rect_x, exclud_last = LineSplit(img, firstname)
    #     if text_rect_x == "Not Found The Line":
    #       return ResultResponse[dict](message="Not Found The Line", code="400")
    #     # text_rect_y = ColumnSplit(cropped_image)
    #     # opencv识别出来得切割X,Y轴得数据
    #     x_splits = text_rect_y
    #     # 切割列时到最左边
    #     x_splits.append(sp[1])
    #     # 切割行从最顶上
    #     y_splits = text_rect_x
    #     y_splits.insert(0, 0)
    #     # 如果是case1,只识别出来两块内容
    #     if case == "case1" and len(rect_x) == 2:
    #       # 仅按行切割case1最后一页内容
    #       image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    #       height, width = image.shape[:2]
    #       for i in range(len(y_splits) - 1):
    #         start_row = y_splits[i]
    #         end_row = y_splits[i + 1]
    #         if start_row >= end_row:
    #           continue
    #         x, y, w, h = 0, start_row, width, (end_row - start_row)
    #         sub_image = image[y:y + h, x:x + w]
    #         cv2.imwrite(f"{current_path}/api/runs/{firstname}_0_{i}.jpg", sub_image)
    #     else:
    #       # 转gray
    #       image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    #       for j in range(len(y_splits) - 1):
    #         for i in range(len(x_splits) - 1):
    #           x_start = max(0, x_splits[i])
    #           x_end = min(image.shape[1], x_splits[i + 1])
    #           y_start = max(0, y_splits[j])
    #           y_end = min(image.shape[0], y_splits[j + 1])
    #
    #           if x_start >= x_end or y_start >= y_end:
    #             continue
    #           cropped_image = image[y_start:y_end, x_start:x_end]
    #           if int(firstname.split("_")[1]) >= 2 and (j == 0 or j == 1):
    #             break
    #           cv2.imwrite(f"{current_path}/api/runs/{firstname}_{j}_{i}.jpg", cropped_image)
    #     SegmentationEffect(img, sp[1], text_rect_x, text_rect_y, firstname)
    #
    # # 拿到P_coskey里面的pdf名称
    # file_save_name = P_coskey.split("_")[1]
    # # 开始检测切片完成的小图片，并返回这个结果csv在服务器中的地址
    # orm_detect = await ocr_detec(filename=file_save_name, col_num=col_num, start_hang=start_hang)
    # time.sleep(5)
    # # 上传至cos
    # cos_key = f'/cv_result_data/{file_save_name}.xlsx'
    # orm_submit = await upload_file(orm_detect, key=cos_key)
    #
    # if not orm_submit:
    #   return ResultResponse[dict](message="上传失败", code="400", result={"code": "base64_data", "local_path": orm_detect, "cos_key": cos_key, "retu_info":[]})
    # return ResultResponse[dict](result={"code": "base64_data", "local_path": orm_detect, "cos_key": cos_key, "retu_info":orm_submit}, code="200")

@celery_slice_image_router.get(
    "-celery_get_status_by_redis_result",
    summary='to get the values by redis key',
    name='to get the values by redis key',
    response_model=ResultResponse[ListResult[TasksInfoOut]]
)
async def celery_to_get_redis_values(params: AllTasksObjectQuery = Depends(),
                                     current_user: AdminUser = Depends(get_current_active_user)
                                     ) -> ResultResponse[ListResult[TasksInfoOut]]:
    current_user = current_user.username
    pdf_name, status, coskey, skip, limit = params.pdf_name, params.status, params.coskey, params.skip, params.limit
    # 获取数据库中所有的值
    query = TasksInfo.filter(is_deleted=False, **ignore_none(
        pdf_name__icontains=pdf_name,
        status__icontains=status,
        coskey__icontains=coskey
    )).all()
    all_count = await query.count()
    query = query.all().order_by('id').offset(cast(int, skip))
    if limit:
        query = query.limit(limit)
    data = await TasksInfoOut.from_queryset(query)
    return ResultResponse[ListResult[TasksInfoOut]](
        result=ListResult[TasksInfoOut](
            all_count=all_count,
            data=data
        )
    )


@celery_slice_image_router.put(
    "-celery_update_status",
    summary='celery update status by result_id',
    name='celery update status by result_id',
    response_model=ResultResponse[TasksInfoOut]
)
async def celery_to_get_redis_values(params: UpdateStatusForResultInfoBase,
                                     current_user: AdminUser = Depends(get_current_active_user)
                                     ) -> ResultResponse[TasksInfoOut]:
    current_user = current_user.username
    task_id, status, coskey = params.task_id, params.status, params.coskey
    # 获取数据库中所有的值
    query = await TasksInfo.filter(id=task_id).update(status=status, coskey=coskey)
    # data = await TasksInfoOut.from_queryset(query)
    return ResultResponse[TasksInfoOut](message="状态更新完成")


@celery_slice_image_router.delete(
    "-celery_delete_task",
    summary='celery delete task by task_id',
    name='celery delete task by task_id',
    response_model=ResultResponse[str]
)
async def celery_delete_by_id(task_id: int,
                              current_user: AdminUser = Depends(get_current_active_user)
                              ) -> ResultResponse[str]:
    try:
        # 执行相关操作，可能会出现重复键违反唯一约束异常
        result = await TasksInfo.filter(id=task_id, is_deleted=False).delete()
    except (IntegrityError, ForeignKeyViolationError) as e:
        print('异常处理')
        message = f"数据删除错误：流程下还有历史任务，无法删除！"
        return ResultResponse[str](
            code=400,
            message=message,
            result=None
        )
    if result == 0:
        raise NOT_FOUND
    else:
        return ResultResponse[str](result='删除成功')
