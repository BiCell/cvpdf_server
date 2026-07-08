import uuid
import json


def base_dict(start, end, color, type=4):
  base_dict = {
    "label": "",
    "coor": [start, end],
    "active": True,
    "creating": False,
    "dragging": False,
    "uuid": uuid.uuid4().__str__(),
    "index": 0,
    "strokeStyle": color,
    "type": type
  }
  # str1 = json.dumps(base_dict)
  return base_dict


def rect_x_y_josn(text_rect_x, sp):  # , text_rect_y
    """
    text_rect_x: 每行内容众向行头坐标
    """
    # 将识别出来的 行线 的坐标返回给前端
    axis_json = []
    for lin in text_rect_x:
        axis_json.append(base_dict([0, lin], [sp[1], lin], "blue"))
    # for cloumns in text_rect_y[::2]:
    #     axis_json.append(base_dict([cloumns, 0], [cloumns, text_rect_x[-1]], "red"))
    return axis_json

   # todo 将识别出来的行列坐标返回前端，用户微调
   # axis_json = []
   #  for lin in text_rect_x:
   #    axis_json.append(base_dict([0, lin], [sp[1], lin], "blue"))
   #  for cloumns in text_rect_y[::2]:
   #    axis_json.append(base_dict([cloumns, 0], [cloumns, text_rect_x[-1]], "red"))
   #  return axis_json

def case1_rect_x_y_josn(text_rect_x, sp, rect_x):
  # todo 将识别出来的行列坐标返回前端，用户微调
  #计算表头高度,在conten识别基础上讲线条下移
  height = rect_x[1] - rect_x[0]
  axis_json = []
  for lin in text_rect_x:
    axis_json.append(base_dict([0, lin+height], [sp[1], lin+height], "blue"))
  # for cloumns in text_rect_y[::2]:
  #   axis_json.append(base_dict([cloumns, 0], [cloumns, text_rect_x[-1]+height], "red"))
  return axis_json



def rect_y_josn(text_rect_x, text_rect_y):
  # todo 将保存的列坐标返回前端，用户微调
  axis_json = []
  for cloumns in text_rect_y:
    axis_json.append(base_dict([cloumns, 0], [cloumns, text_rect_x[-1]], "red"))
  return axis_json

def case1_rect_y_josn(text_rect_x, text_rect_y, rect_x):
  # todo 将保存的列坐标返回前端，用户微调
  #计算表头高度,在conten识别基础上讲线条下移
  height = rect_x[1] - rect_x[0]
  axis_json = []
  for cloumns in text_rect_y:
    axis_json.append(base_dict([cloumns, 0], [cloumns, text_rect_x[-1]+height], "red"))
  return axis_json

# def case1_rect_x_y_josn(text_rect_x, text_rect_y, sp, rect_x):
#   # todo 将识别出来的行列坐标返回前端，用户微调
#   #计算表头高度,在conten识别基础上讲线条下移
#   height = rect_x[1] - rect_x[0]
#   axis_json = []
#   for lin in text_rect_x:
#     axis_json.append(base_dict([0, lin+height], [sp[1], lin+height], "blue"))
#   for cloumns in text_rect_y[::2]:
#     axis_json.append(base_dict([cloumns, 0], [cloumns, text_rect_x[-1]+height], "red"))
#   return axis_json
