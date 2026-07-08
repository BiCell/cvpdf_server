# task_get_result

import os
from celery_tasks.celery import cel
from models import ResultGetTasks, TasksInfo
from celery.result import AsyncResult
from datetime import datetime


@cel.task
async def get_result_by_id():
    """
    该定时任务无参数, 该函数会直接直接遍历result_get_tasks中所有waiting状态下的所有任务id
    并尝试根据此id去获取结果，
    同时更新ResultGetTasks中的状态，
    也更新TasksInfo中的状态"""
    ids = await ResultGetTasks.filter(status="waiting").values_list("id", flat=True)
    if not ids:
        ctime = datetime.now()
        out_message = f"{ctime}--此轮没有要执行的对象，6秒后再次重启......"
        return out_message
    for id_ in ids:
        result_info = await ResultGetTasks.filter(id=id_).first()
        async_result = AsyncResult(id=result_info.result_id, app=cel)

        if async_result.successful():
            result = async_result.get()
            print(result)
            # result.forget() # 将结果删除,执行完成，结果不会自动删除
            # async.revoke(terminate=True)  # 无论现在是什么时候，都要终止
            # async.revoke(terminate=False) # 如果任务还没有开始执行呢，那么就可以终止。
            await ResultGetTasks.filter(id=id_).update(status="complete")
            await TasksInfo.filter(id=result_info.task_id).update(status="识别完成", url=result["coskey"])
        elif async_result.failed():
            await TasksInfo.filter(id=result_info.task_id).update(status="识别失败")
            print('执行失败')
        elif async_result.status == 'PENDING':
            print('任务等待中被执行')
        elif async_result.status == 'RETRY':
            print('任务异常后正在重试')
        elif async_result.status == 'STARTED':
            print('任务已经开始被执行')

    ctime = datetime.now()
    out_message = f"{ctime}--轮询检测结果状态完成，6秒后再次重启......"
    return out_message


@cel.task
async def delete_task_execute_in_celery(result_id):
    """
    通过result_id停止在celery中的执行，
    修改ResultGetTasks中对应任务的状态为deleted，
    修改TasksInfo中的任务状态为识别失败"""
    # 修改ResultGetTasks中的status状态
    await ResultGetTasks.filter(result_id=result_id).update(status="deleted")
    # 开始取消任务
    celery_control = "Control(celery.app)"
    celery_control.revoke(str(id), terminate=True)  # 关闭celery任务
    return "撤销成功"


