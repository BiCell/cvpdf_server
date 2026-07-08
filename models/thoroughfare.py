from .base import BaseModel, fields


class ThoroughfareTable(BaseModel):
  """列切割通道"""
  name = fields.CharField(max_length=256, unique=True, null=False, description="名称")
  y_lable = fields.JSONField(default={}, description="列轴数据标签")
  desc = fields.CharField(max_length=256, null=True, description="备注信息")
  case = fields.ForeignKeyField(
    "cv.CaseExample",
    null=False,
    # default=None,
    on_delete=fields.CASCADE,
    related_name="thoroughfaretable",
    description="表格样式"
  )


  class Meta:
    table = "thoroughfaretable"

  class PydanticMeta:
    exclude = ["is_deleted"]


class CaseExample(BaseModel):
  """表格样式展示"""
  name = fields.CharField(max_length=256, unique=True, null=False, description="名称")
  image = fields.CharField(max_length=256, null=True, description="样例图片")
  desc = fields.CharField(max_length=256, null=True, description="备注信息")

  class Meta:
    table = "case_example"

  class PydanticMeta:
    exclude = ["is_deleted"]


class RunHistory(BaseModel):
  """历史运行输出的excel"""
  name = fields.CharField(max_length=256, unique=True, null=False, description="名称")
  coskey = fields.CharField(max_length=256, null=True, description="cos连接")
  desc = fields.CharField(max_length=256, null=True, description="备注信息")
  Thoroughfare = fields.ForeignKeyField(
    "cv.ThoroughfareTable",
    null=True,
    # default=None,
    on_delete=fields.CASCADE,
    related_name="run_history",
    description="列通道"
  )
  case = fields.ForeignKeyField(
    "cv.CaseExample",
    null=True,
    # default=None,
    on_delete=fields.CASCADE,
    related_name="run_history",
    description="行识别通道"
  )
  class Meta:
    table = "run_history"

  class PydanticMeta:
    exclude = ["is_deleted"]
