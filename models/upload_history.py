from .base import BaseModel, fields

class PdfUploadRecord(BaseModel):
    """pdf在前端上传后，后端能正确拿到的记录"""
    username = fields.CharField(max_length=64, unique=False, null=False, description="用户名")
    nickname = fields.CharField(max_length=64, null=True, description="昵称")
    p_coskey = fields.CharField(max_length=128, null=False, description="pdf上传到coskey的路径")
    status = fields.CharField(max_length=11, null=True, description="是否正确获取并转为图片（“已转化/转化失败）")

    class Meta:
        table = "pdf_upload_record"

    class PydanticMeta:
        exclude = ['is_deleted', 'is_super']


class PdfImageUploadRecord(BaseModel):
    """后台管理用户表"""
    username = fields.CharField(max_length=64, unique=False, null=False, description="用户名")
    nickname = fields.CharField(max_length=64, null=True, description="昵称")
    p_coskey = fields.CharField(max_length=128, null=False, description="pdf上传到coskey的路径")
    status = fields.CharField(max_length=11, null=True, description="图片是否上传成功（“成功/失败）")
    Affiliation_pdf = fields.ForeignKeyField(
        "cv.PdfUploadRecord",  # 这是用于将AdminRole表连接到AdminUser表，cv.AdminUser是目标模型的完整路径
        null=False,
        on_delete=fields.CASCADE,
        # 这是一个选项，它定义了如何在目标模型中处理外键相关的删除操作。在这里，我们将其设置为Cascade，意味着当与此外键相关联的Projects记录被删除时，与之相关的ProjectResource记录也将被级联删除。
        related_name="Affiliation_pdf",
        description="所属pdf"
    )

    class Meta:
        table = "admin_user"

    class PydanticMeta:
        exclude = ['is_deleted', 'is_super']