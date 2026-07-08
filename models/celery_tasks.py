from .base import BaseModel, fields


class TasksInfo(BaseModel):
    """celery在提交任务到任务队列时生成对应的所有记录信息"""
    pdf_name = fields.CharField(default=None, max_length=128, null=True, description="上传的pdf文件名称")
    # result_id = fields.IntField(null=True, description="redis任务队列中的任务所对应的结果id")
    status = fields.CharField(default="识别中", max_length=128, null=False, description="识别状态('识别中'/'识别完成'/‘识别失败’)")
    coskey = fields.CharField(default=None, max_length=128, null=True, description="识别完成的coskey")
    class Meta:
        table = "tasks_info"

    class PydanticMeta:
        exclude = ['is_deleted']


class ResultGetTasks(BaseModel):
    """用于存储任务队列中任务id与结果id的对应关系"""
    task_id = fields.IntField(null=True, description="celery中的任务id")
    result_id = fields.CharField(max_length=128, description="redis任务队列中的任务所对应的结果id")
    status = fields.CharField(max_length=128, null=True, description="执行的状态('waiting'/'complete'/'deleted')")

    class Meta:
        table = "result_get_tasks"

    class PydanticMeta:
        exclude = ['is_deleted']
