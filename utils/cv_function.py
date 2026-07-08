import cv2
import os
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import math
import glob
from utils.cvtool.paddleocr import PaddleOCR

ocr = PaddleOCR(use_angle_cls=True, lang='ch', vis=False)


def spli_by_coordinate(img, box_coor):  # 根据坐标切割图片
    """传入灰度图与框的坐标"""
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    x_star = box_coor[0][0]
    x_end = box_coor[1][0]
    y_star = box_coor[0][1]
    y_end = box_coor[1][1]
    crop = img_gray[y_star:y_end, x_star:x_end]
    # crop = cv2.blur(crop, (3, 3))
    return crop


# append(a,c,axis=0) # 按行增长方向拼接(垂直拼接)
def has_text(image):  # 判断是否有文字
    """传入已读的图片矩阵"""
    def count_adjacent_changes(numbers):  # 统计纵向每行像素点的变化次数
        count = 0
        for i in range(len(numbers) - 1):
            if numbers[i] != numbers[i+1]:
                count += 1
        return count
    # 转为灰度图，方便进行像素点的变换检测
#     gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 通过二值化后进行判断，(是否更准一点--尝试中)
    ret, binary_img = cv2.threshold(image, 5, 255, cv2.THRESH_BINARY)
    # _, binary_img = cv2.threshold(crop, 127, 255, cv2.THRESH_BINARY)
    shap = binary_img.shape
#     print(shap)
    x = shap[0]
    y = shap[1]
    con = []
    for i in range(x):
        con.append(count_adjacent_changes(binary_img[i]))
#     print("所有行变化系数", con)
    judge = [i for i in con if i > 1]
    if len(judge) > 1:
        return True
    else:
        return True
def organize_rec_content(matrix): # 识别文字，拼一起
    """参数：
        matrix：传入的为矩阵信息，
        在识别出来后，将分散的内容合理拼接为一行
    """
    if has_text(matrix):
        content = ocr.ocr(matrix, cls=True)
        if content[0]:
            merg = [i[-1][0] for i in content[0]]
            content = " ".join(merg)
        else:
            content = ""
    else:
        content = ""

    return content

def ocr_content(info):   # 专为多进程操作打包的
    mareix = info["content"]
    content = organize_rec_content(mareix)
    info["content"] = content
    return info


def set_new_json(box_coor_json):
    types = []  # 拿到所有颜色框的类型
    for i in box_coor_json:
        types.append(i["strokeStyle"])
        types = list(set(types))

    new_json = []
    coor_poi = []  # 列名框的左上角x坐标
    for ty in types:
        tem = []
        cell_dict = {}
        for i in box_coor_json:
            if ty == i["strokeStyle"]:
                tem.append(i)
        if len(tem) == 1:       # 增加了，若只框了一个框，则直接将其默认为框的是内容
            cell_dict["head"] = []
            cell_dict["content"] = tem[0]["coor"]
            cell_dict["strokeStyle"] = tem[0]["strokeStyle"]
            coor_poi.append(tem[0]["coor"][0][0])
        elif tem[1]["coor"][0][1] > tem[0]["coor"][0][1]:  # 同类对比，坐标在下方的，为内容，上面的为头
            cell_dict["head"] = tem[0]["coor"]
            cell_dict["content"] = tem[1]["coor"]
            cell_dict["strokeStyle"] = tem[0]["strokeStyle"]
            coor_poi.append(tem[1]["coor"][0][0])
        else:
            cell_dict["head"] = tem[1]["coor"]
            cell_dict["content"] = tem[0]["coor"]
            cell_dict["strokeStyle"] = tem[0]["strokeStyle"]
            coor_poi.append(tem[0]["coor"][0][0])
        new_json.append(cell_dict)

    # 根据坐标(列名框的左上角x坐标)的位置关系来确认 列 的先后次序  /  若列名为空
    for num in range(len(coor_poi)):
        for col in new_json:
            if sorted(coor_poi)[num] == col["content"][0][0]:
                col["col_order"] = num

    # 根据确定的先后次序来，即col_order，从新按编号排序，以免乱序
    new_json = [j for i in range(len(new_json)) for j in new_json if j["col_order"] == i]
    # 此排序方式可优化为  new_json = sorted(new_json, key=lambda x: x['col_order'])
    return new_json

def sort_path(path, type):
    pattern = os.path.join(path, f'*.{type}')  # 修改为你需要的图片格式
    messy_path = glob.glob(pattern)
    ready_files = []
    for num in range(len(messy_path)):
        for i in messy_path:
            if i[:-4].split("_")[-1] == str(num):
                ready_files.append(i)
    return ready_files

# channel 2以上特有
##########################################################################################
def level_line(img):  # 根据灰度背景进行横向画线
    """传入已读的图片矩阵"""
    sp = img.shape
    sz1, sz2, sz3 = sp[0], sp[1], sp[2]  # height(rows) of image
    # 转灰度图
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # # 定义要转换为白色的像素范围
    lower_range, upper_range = 230, 240
    # 创建一个掩膜，将不在指定范围内的像素置为黑色，其他像素保持不变
    mask = cv2.inRange(gray_img, lower_range, upper_range)
    # 滤波器
    mask = cv2.medianBlur(mask, 3)  # 核尺寸是大于1的奇数
    # 将处理的的图片进行传递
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
    # cv2.imshow("hori_projection_img", hori_projection_img)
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
                text_rect_x.append(start_x)
                text_rect_x.append(i + 1)
    print(text_rect_x)
    return text_rect_x


def matrix_content(ready_files, new_json, rows):
    """ready_files:拍好序的图片路径
       new_json：将表头与内容位置的框对应放
     """
    # 开始根据列名的解析对内容进行切分

    steps_list = ["page0"] * len(new_json)  # 用于记录每列初始位置的跳格数
    a_list = ["page0"] * len(new_json)
    all_page_result = None
    for page_num, img_path in enumerate(ready_files):
        steps = []  # 用于存储每页该
        a_s = []
        complte_result = None  # 用于单页所有内容暂存
        img = cv2.imread(img_path)
        # 根据灰色背景进行画行线， 此法有很大局限性
        hs = level_line(img)
        print(f"page_{page_num}:\n", hs)
        for json_num, step_on, a_start in zip(range(len(new_json)), steps_list, a_list):
            # 拿到内容框的纵坐标值
            mi = new_json[json_num]["content"][0][1]
            ma = new_json[json_num]["content"][1][1]
            print(f"col_{json_num}\n => mi:", mi, "; ma:", ma)
            a, b = None, None  # 存储每列在高度的索引区间
            for num, val in enumerate(hs):
                if val > mi and a is None:
                    a = num - 1

                if val > ma and b is None:
                    b = num - 1

            print("index_in_hs: a:", a, "; b:", b)
            a_s.append(a)
            # 利用a， b的值确定数值的起始情况，，以及周期规律
            step = b - a
            steps.append(step)
            tem = []
            # 第一页直接使用计算出来的step
            if all(x == "page0" for x in steps_list):
                for i in range(a, len(hs), rows):
                    tem.append([[new_json[json_num]["content"][0][0], hs[i]],
                                [new_json[json_num]["content"][1][0], hs[i + 1 + step]]])
                    if i + 1 + rows >= len(hs):
                        break
            else:
                for i in range(a_start, len(hs), rows):
                    tem.append([[new_json[json_num]["content"][0][0], hs[i]],
                                [new_json[json_num]["content"][1][0], hs[i + 1 + step_on]]])
                    if i + 1 + rows >= len(hs):
                        break
            # 将表头的坐标放在内容坐标的首位
            if page_num == 0:
                tem.insert(0, new_json[json_num]["head"])
            # 定义一个空DataFrame来接收整个的坐标信息，方便后续拼接
            tem_df = pd.DataFrame(index=range(len(tem)), columns=[0])
            for num, val in enumerate(tem):
                tem_df.iloc[num, 0] = spli_by_coordinate(img, val)

            if complte_result is None:
                complte_result = tem_df
            else:
                complte_result = pd.concat([complte_result, tem_df], axis=1)

            # 将本页最终出的DataFrame进行编号
            complte_result.columns = range(complte_result.shape[1])
            # 将第一页每一列的初内容步数进行保存
        if all(x == 'page0' for x in steps_list):
            steps_list = steps
            a_list = a_s
        else:
            pass
        if all_page_result is None:
            all_page_result = complte_result
        else:
            all_page_result = pd.concat([all_page_result, complte_result], axis=0)
    return all_page_result


# channel 3 特有
##############################################################
def vertical_line(img, strt, end):  # 传入灰度图，根据列名基准行进行纵向画线[img, 12, 34]
    """参数：灰度图，所属行的上下纵坐标"""
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cropped_image = gray_img[strt: end]
    sp = cropped_image.shape
    print("图像信息：", sp)
    sz1, sz2 = sp[0], sp[1]  # height(rows) of image; width(columns) of image
    print('width: %d \n height: %d \n ' % (sz2, sz1))
    inverted_image = cv2.bitwise_not(cropped_image)
    # # 定义要转换为白色的像素范围
    lower_range, upper_range = 40, 255
    # 创建一个掩膜，将不在指定范围内的像素置为黑色，其他像素保持不变
    mask = cv2.inRange(inverted_image, lower_range, upper_range)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (12, 6))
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


def relation_coor_cont(hs, ws, rows, wh_num):
    """
    根据求出的横纵坐标，拿到每组中同类的数据。
    参数：
       hs:纵向坐标[0,23,34,45] 注意要处理为从0开始
       ws:横向坐标d[12,34,44,74] 注意要以画的第一条纵线的横向坐标开始
       rows:多少行一组的。（前端肉眼辨别）

    返回列表套字典，每个字典有坐标与内容的关系
    """
    # 一组多行情况，每组第 对应 行坐标，并把基准行对应的所有内容跟，全部打上坐标
    relate_write = []
    for i, n in zip(range(wh_num, len(hs), rows), range(len(range(0, len(hs), rows)))):
        for j in range(len(ws)):
            relate_write.append(
                {"image_name": f"page_1_{n}_{j}", "image_content": [[ws[j], hs[i]], [ws[j + 1], hs[i + 1]]]})
            if j + 2 == len(ws):
                break
        if i + 1 + rows >= len(hs):
            break  # 这里的判断逻辑需要注意
    return relate_write


def content_map(specific_format):  # 将内容按坐标显示为一表格
    """只能针对relation_coor_cont()函数命名格式的数据
    [{'image_name': 'page_1_0_0', 'image_content': [[36, 0], [118, 28]]},。。。]
    参数：
        specific_format：按照指定格式命名的列表套字典数据
    返回：
        返回根据坐标放回image_content内容的DataFrame
    """
    w = []
    h = []
    for i in specific_format:
        coor = i["image_name"].split("_")
        w.append(int(coor[-1]))
        h.append(int(coor[-2]))
    # 生成对应尺寸的dataframe
    null_df = pd.DataFrame(index=range(max(h) + 1), columns=range(max(w) + 1))
    for i in specific_format:
        coor = i["image_name"].split("_")
        null_df.loc[int(coor[-2]), int(coor[-1])] = i["image_content"]
    return null_df


def merge_cols_content(df, conc):  # conc样例= [[0,1,2],[3,6]]  # 根据合并的要求，合并所选列
    """
    参数：
    df：要处理的数据（列名统一从0开始到右的数字编号）
    conc：要合并的列名组合，不能重复合并，例如[[0,1,2],[3,6]]，合并后显示在每组第一个列号下
    """
    for group in conc:
        df[group[0]] = df[group].apply(lambda x: ' '.join(x.astype(str)), axis=1)
        df = df.drop(group[1:], axis=1)
    return df


def multi_cor(info):
    content = organize_rec_content(info["image_content"])
    info["image_content"] = content
    return info


# 两个框的交集是否有交集
def intersect(box1, box2):
    """
    参数：box1:[[538, 243], [634, 305]]
          box2:[[443, 309], [443, 309]]
    """
    if (box2[1][0]>box1[0][0] and
        box2[0][0]<box1[1][0] and
        box2[1][1]>box1[0][1] and
        box2[0][1]<box1[1][1]):
        return True
    else:
        return False