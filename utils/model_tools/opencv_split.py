import cv2
import os
import numpy as np
import math
current_path = os.getcwd()

def LineSplit(img, filename):
    # todo 按灰色得行进行识别切割，输出第一行数据图以及保存最后一行数据图片
    if filename == None:
        return "must be passed filename"
    sp = img.shape
    print("原始图像信息：", sp)
    sz1 = sp[0]  # height(rows) of image
    sz2 = sp[1]  # width(columns) of image
    sz3 = sp[2]  # the pixels value is made up of three primary colors
    print('width: %d \n height: %d \n number: %d' % (sz2, sz1, sz3))
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # # 定义要转换为白色的像素范围
    lower_range = 230
    upper_range = 240
    # 创建一个掩膜，将不在指定范围内的像素置为黑色，其他像素保持不变
    mask = cv2.inRange(gray_img, lower_range, upper_range)
    # 滤波器
    mask = cv2.medianBlur(mask, 3)  # 核尺寸是大于1的奇数
    threshold_img = mask
    # 水平投影分割图像
    gray_value_x = []
    for i in range(sz1):
        white_value = 0
        for j in range(sz2):
            if threshold_img[i, j] == 255:
                white_value += 1
        gray_value_x.append(white_value)
    # 创建图像显示水平投影分割图像结果
    hori_projection_img = np.zeros((sp[0], sp[1], 1), np.uint8)
    for i in range(sz1):
      for j in range(gray_value_x[i]):
        hori_projection_img[i, j] = 255
    text_rect = []

    # 根据水平投影分割识别行
    inline_x = 0
    start_x = 0
    text_rect_x = []
    for i in range(len(gray_value_x)):
        if inline_x == 0 and gray_value_x[i] > 5:
            inline_x = 1
            start_x = i
        elif inline_x == 1 and gray_value_x[i] < 5 and (i - start_x) > 1:
            inline_x = 0
            if i - start_x > 5:
                text_rect_x.append(start_x - 1)
                text_rect_x.append(i + 1)

    # 切割第一行数据
    # 定义切割区域的坐标
    if len(text_rect_x) == 0:
        return "Not Found The Line", "Not Found The Line", "Not Found The Line"
    x, y, w, h = 0, 0, sz2, text_rect_x[0]
    # 根据坐标切割图像
    cropped_image = gray_img[y:y + h, x:x + w]
    # 单独切割最下面一行数据图片保存
    exclud_last = gray_img[0:text_rect_x[-1], 0:sz2]
    # if not os.path.exists("images"):
    #     os.makedirs("images")
    #     cv2.imwrite(f'images/{filename}_last.jpg', last)
    # else:
    #     cv2.imwrite(f'images/{filename}_last.jpg', last)

    # 输出切割得第一行数据图片以及最后一行数据得图片
    return text_rect_x  # , cropped_image,exclud_last


def ColumnSplit(cropped_image):
    # todo 按第一行数据文字区域进行切割，输出切割列得数据
    sp = cropped_image.shape
    print("title图像信息：", sp)
    sz1 = sp[0]  # height(rows) of image
    sz2 = sp[1]  # width(columns) of image
    print('width: %d \n height: %d \n ' % (sz2, sz1))
    inverted_image = cv2.bitwise_not(cropped_image)
    # # 定义要转换为白色的像素范围
    lower_range = 20
    upper_range = 255
    # 创建一个掩膜，将不在指定范围内的像素置为黑色，其他像素保持不变
    mask = cv2.inRange(inverted_image, lower_range, upper_range)

    # 来个膨胀
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (6, 3))
    threshold_img = cv2.dilate(mask, kernel)

    # 垂直投影分割图像
    gray_value_y = []
    for i in range(sz2):
      white_value = 0
      for j in range(sz1):
        if threshold_img[j, i] == 255:
          white_value += 1
      gray_value_y.append(white_value)

    text_rect = []
    # 根据垂直投影分割识别列
    inline_y = 0
    start_y = 0
    text_rect_y = []
    for i in range(len(gray_value_y)):
      if inline_y == 0 and gray_value_y[i] > 5:
        inline_y = 1
        start_y = i
      elif inline_y == 1 and gray_value_y[i] < 5 and (i - start_y) > 2:
        inline_y = 0
        if i - start_y > 10:
          text_rect_y.append(start_y - 1)
          text_rect_y.append(i + 1)
    return text_rect_y


def SegmentationEffect(img, width, text_rect_x, text_rect_y, filename):
    # todo 保存分割效果图片
    # 先删除最下面一行数据
    img = img[0:text_rect_x[-1], 0:width]
    # 生成线段
    lines_Y = []
    line = []
    for lin in text_rect_x:
      line.append((0, lin))
      line.append((width, lin))
      lines_Y.append(line)
      line = []

    # 定义线条的颜色（BGR 格式）
    color = (255, 0, 0)

    # 定义线条的粗细
    thickness = 1

    # 在图像上绘制多条线段
    for line in lines_Y:
      start_point, end_point = line
      cv2.line(img, start_point, end_point, color, thickness)

    # 生成线段
    lines_X = []
    line = []
    for lin in text_rect_y[::2]:
      line.append((lin, 0))
      line.append((lin, 911))
      lines_X.append(line)
      line = []

    # 定义线条的颜色（BGR 格式）
    color = (0, 0, 255)

    # 定义线条的粗细
    thickness = 1

    # 在图像上绘制多条线段
    for line in lines_X:
      start_point, end_point = line
      cv2.line(img, start_point, end_point, color, thickness)
    if not os.path.exists("run"):
      os.makedirs("run")
      cv2.imwrite(f'run/{filename}_effect.jpg', img)
    else:
      cv2.imwrite(f'run/{filename}_effect.jpg', img)


def get_positive_indices(numbers):  # 获得正指数
    result = []
    prev_positive = False

    for i, num in enumerate(numbers):
      if num > 0:
        if not prev_positive:  # 如果之前的数字不是正数，则记录当前索引
          result.append(i)
        prev_positive = True
      else:
        prev_positive = False

    return result


def Case1LineSplit(image):
    """对 三段主线 即粗线进行识别"""
    sp = image.shape
    sz1 = sp[0]  # height(rows) of image
    sz2 = sp[1]  # width(columns) of image
    sz3 = sp[2]  # the pixels value is made up of three primary colors
    # 转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    # 转为二值图
    ret, binary = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
    # 膨胀算法的色块大小
    h, w = binary.shape
    hors_k = int(math.sqrt(w) * 0.9)
    vert_k = int(math.sqrt(h) * 0.9)
    # 白底黑字，膨胀白色横向色块，抹去文字和竖线，保留横线
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (hors_k, 1))
    hors = ~cv2.dilate(binary, kernel, iterations=2)  # 迭代两次，尽量抹去文本横线，变反为黑底白线
    y_coordinates = []
    for contour in hors:
      x, y, w, h = cv2.boundingRect(contour)
      y_coordinates.append(y)
    text_rect_x = get_positive_indices(y_coordinates)
    if len(text_rect_x) == 0:
      return "Not Found The Line"
    elif len(text_rect_x) > 2:
      x, y, w, h = 0, text_rect_x[0], sz2, text_rect_x[2] - text_rect_x[0]
    elif len(text_rect_x) == 2:
      x, y, w, h = 0, text_rect_x[0], sz2, text_rect_x[1] - text_rect_x[0]
    content = image[y:y + h, x:x + w]
    return text_rect_x  # , content  这里直接返回三条线的坐标


def Case1CloumnsSplit(image, text_rect_x):
    """返回的数据是  每 列  名的起始位置"""
    if len(text_rect_x) < 3:
      return "not found gauge outfit"
    sp = image.shape
    sz2 = sp[1]  # width(columns) of image
    gray_img = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    x, y, w, h = 0, text_rect_x[0], sz2, text_rect_x[1] - text_rect_x[0]
    cropped_image = gray_img[y:y + h, x:x + w]
    sp = cropped_image.shape
    sz1 = sp[0]  # height(rows) of image
    sz2 = sp[1]  # width(columns) of image
    # # 定义要转换为白色的像素范围
    lower_range = 20
    upper_range = 255
    inverted_image = cv2.bitwise_not(cropped_image)
    # 创建一个掩膜，将不在指定范围内的像素置为黑色，其他像素保持不变
    mask = cv2.inRange(inverted_image, lower_range, upper_range)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (10, 3))
    threshold_img = cv2.dilate(mask, kernel)
    # 垂直投影分割图像
    gray_value_y = []
    for i in range(sz2):
      white_value = 0
      for j in range(sz1):
        if threshold_img[j, i] == 255:
          white_value += 1
      gray_value_y.append(white_value)
    # 创建图像显示垂直投影分割图像结果
    veri_projection_img = np.zeros((sp[0], sp[1], 1), np.uint8)
    for i in range(sz2):
      for j in range(gray_value_y[i]):
        veri_projection_img[j, i] = 255
    text_rect = []
    # 根据垂直投影分割识别列
    inline_y = 0
    start_y = 0
    text_rect_y = []
    for i in range(len(gray_value_y)):
      if inline_y == 0 and gray_value_y[i] > 5:
        inline_y = 1
        start_y = i
      elif inline_y == 1 and gray_value_y[i] < 5 and (i - start_y) > 2:
        inline_y = 0
        if i - start_y > 10:
          text_rect_y.append(start_y - 1)
          text_rect_y.append(i + 1)
    return text_rect_y


def Case1ContentSplit(image, text_rect_x):
    """返回的数据是  每 行  的起始位置"""
    sp = image.shape
    sz1 = sp[0]  # height(rows) of image
    sz2 = sp[1]  # width(columns) of image
    if len(text_rect_x) > 2:
      x, y, w, h = 0, text_rect_x[1], sz2, text_rect_x[2] - text_rect_x[1]
    elif len(text_rect_x) == 2:
      x, y, w, h = 0, text_rect_x[0], sz2, text_rect_x[1] - text_rect_x[0]
    else:
      return "not found content"
    content = image[y:y + h, x:x + w]
    sp = content.shape
    sz1 = sp[0]  # height(rows) of image
    sz2 = sp[1]  # width(columns) of image
    gray_img = cv2.cvtColor(content, cv2.COLOR_BGR2GRAY)
    # # 定义要转换为白色的像素范围
    inverted_image = cv2.bitwise_not(gray_img)
    # # 定义要转换为白色的像素范围
    lower_range = 10
    upper_range = 255
    # 创建一个掩膜，将不在指定范围内的像素置为黑色，其他像素保持不变
    mask = cv2.inRange(inverted_image, lower_range, upper_range)
    # kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 3))
    # threshold_img = cv2.dilate(mask, kernel)
    # 水平投影分割图像
    threshold_img = mask
    gray_value_x = []
    for i in range(sz1):
      white_value = 0
      for j in range(sz2):
        if threshold_img[i, j] == 255:
          white_value += 1
      gray_value_x.append(white_value)

    # 创建图像显示水平投影分割图像结果
    hori_projection_img = np.zeros((sp[0], sp[1], 1), np.uint8)
    for i in range(sz1):
      for j in range(gray_value_x[i]):
        hori_projection_img[i, j] = 255
    text_rect = []
    # 根据水平投影分割识别行
    inline_x = 0
    start_x = 0
    content_x = []
    for i in range(len(gray_value_x)):
      if inline_x == 0 and gray_value_x[i] > 5:
        inline_x = 1
        start_x = i
      elif inline_x == 1 and gray_value_x[i] < 10 and (i - start_x) > 5:
        inline_x = 0
        if i - start_x > 10:
          content_x.append(start_x - 1)
          content_x.append(i + 1)
    content_x_axis = content_x[::2]
    content_x_axis.append(content_x[-1])
    return content_x_axis



# if __name__ == '__main__':
#
#     folder_path = 'test'  # 文件夹路径
#
#     for filename in os.listdir(folder_path):
#         if filename.endswith('.jpg') or filename.endswith('.jpg'):  # 只处理图片文件
#             image_path = os.path.join(folder_path, filename)
#             img = cv2.imread(image_path)
#             sp = img.shape
#             firstname = filename.split('.')[0]
#             cropped_image, text_rect_x = LineSplit(img, firstname)
#             text_rect_y = ColumnSplit(cropped_image)
#             # opencv识别出来得切割X,Y轴得数据
#             x_splits = text_rect_y[::2]
#             # 切割列时到最左边
#             x_splits.append(sp[1])
#             # 切割行从最顶上
#             y_splits = text_rect_x
#             y_splits.insert(0, 0)
#             # 转gray
#             image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#             for j in range(len(y_splits) - 1):
#                 for i in range(len(x_splits) - 1):
#                     x_start = max(0, x_splits[i])
#                     x_end = min(image.shape[1], x_splits[i + 1])
#                     y_start = max(0, y_splits[j])
#                     y_end = min(image.shape[0], y_splits[j + 1])
#
#                     if x_start >= x_end or y_start >= y_end:
#                         continue
#                     cropped_image = image[y_start:y_end, x_start:x_end]
#                     cv2.imwrite(f'images/{firstname}_{j}_{i}.jpg', cropped_image)
#             SegmentationEffect(img, sp[1], text_rect_x, text_rect_y, firstname)
