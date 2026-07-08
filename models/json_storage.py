from .base import BaseModel, fields


class JsonUsedRecord(BaseModel):
    """pdf在识别画框时 保存的json"""
    json_name = fields.CharField(max_length=64, unique=True, null=False, description="本次画框的名字")
    rows = fields.IntField(null=True, description="表头行数")
    channel = fields.CharField(max_length=128, null=True, description="所属通道('channel1'/'channel2'/'channel3')")
    boxs_coor = fields.JSONField(max_length=512, null=True, description="画完框后的具体坐标列表")
    p_coskey = fields.CharField(max_length=128, null=True, description="画完框后的具体坐标列表")
    local_path = fields.CharField(max_length=128, null=True, description="当前次对应的后端pdf图片存储路径")
    class Meta:
        table = "json_used_record"

    class PydanticMeta:
        exclude = ['is_deleted']
