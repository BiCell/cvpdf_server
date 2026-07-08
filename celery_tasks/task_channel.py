# task01
from core.response import ResultResponse
import pandas as pd
import os
import cv2
from typing import Optional
import shutil
from celery_tasks.celery import cel
from core.sdk.tencent_cloud import get_cos
from config import settings
from qcloud_cos.cos_exception import CosClientError, CosServiceError
import multiprocessing
from utils.cv_function import set_new_json, sort_path, level_line, spli_by_coordinate, matrix_content, ocr_content, \
    organize_rec_content, vertical_line, relation_coor_cont, content_map, multi_cor, merge_cols_content, intersect
import requests
import datetime


url = "http://127.0.0.1:21992/api/v1/celery-ocr-celery_update_status"
current_path = os.getcwd()
# pdf_path = f"{current_path}//pdfs//output.pdf"  # 替换为实际的输出路径
# output_folder = f"{current_path}//api/output_images//"  # 图片输出文件夹路径
# runs_folder = f"{current_path}//api//runs//"  # 识别的切割的图片文件夹


# 多线程方法封装，方便调用
# def multiprocess(coor_data, ocr_content, pro=4):
#     pool = multiprocessing.Pool(processes=pro)
#     all_content_result = pool.map(ocr_content, coor_data)
#     pool.close()
#     pool.join()
#     return all_content_result


def upload_file(file_path, key):
    client = get_cos()
    response = []
    for i in range(0, 10):
        try:
            response = client.upload_file(
                Bucket=settings.TENCENT.COS.BUCKET,
                Key=key,
                LocalFilePath=file_path),
        except CosClientError or CosServiceError as e:
            print(e)
    return response


@cel.task  # channel 1 recognition pages handle row and box
def handle_row_and_box_task(job_id: int,  # 创建的任务记录id
                            local_path: str,
                            web_json: Optional[list] = None,
                            p_coskey: str = None,
                            rows: Optional[int] = 1,
                            current_user: str = None,
                            ):
    # 在开始就将识别历史存入数据库
    # history_rec = await
    # r.set(f'{current_user}_process', 1)
    # r.set(f'{current_user}_process_whole', 2)
    now_time = datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')
    web_json = sorted(web_json, key=lambda x: int(x['page'].split("_")[-1]))
    all_page_result = None
    ready_files = sort_path(local_path, "jpg")  # 排序好的图片地址
    # 将每页的json与路径进行绑定式的处理，以免错位
    for page_num, (img_path, page_json) in enumerate(zip(ready_files, web_json)):
        coordinates = page_json["coordinates"]
        # 因为前端传回的是线与框坐标的混合体，将 线，框 坐标分开装
        line_coor_hs = []
        box_coor_json = []
        for json in coordinates:
            if json["type"] == 4:    # 线条
                line_coor_hs.append(json)
            else:                    # 矩形框
                box_coor_json.append(json)
        # 在box_coor_json的基础上, 将同类的框以及前后次序进行处理并返回
        new_json = set_new_json(box_coor_json)
        # 将线的高度列表拿到（与通道2的区别）
        hs = sorted(list(map(lambda x: x["coor"][0][1], line_coor_hs)))
        img = cv2.imread(img_path)

        complte_result = None  # 用于单页所有内容暂存
        # 判断框的位置，然后开始识别
        for json_num in range(len(new_json)):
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
            # 根据规律拿到每个切割部分的标准坐标
            step = b - a
            tem = []
            # 计算当前列每个内容的坐标
            for i in range(a, len(hs), rows):
                tem.append([[new_json[json_num]["content"][0][0], hs[i]],
                            [new_json[json_num]["content"][1][0], hs[i + 1 + step]]])
                if i + 1 + rows >= len(hs):
                    break

            # 将表头的坐标放在内容坐标的首位
            if new_json[json_num]["head"]:
                tem.insert(0, new_json[json_num]["head"])

            # 定义一个空DataFrame来接收整个单页识别完成的信息，方便后续拼接
            tem_df = pd.DataFrame(index=range(len(tem)), columns=[0])
            for num, val in enumerate(tem):
                tem_df.iloc[num, 0] = organize_rec_content(spli_by_coordinate(img, val))

            if complte_result is None:
                complte_result = tem_df
            else:
                complte_result = pd.concat([complte_result, tem_df], axis=1)

            # 将本页最终出的DataFrame进行编号
            complte_result.columns = range(complte_result.shape[1])
        # 将每一页的数据进行纵向拼接
        if all_page_result is None:
            all_page_result = complte_result
        else:
            all_page_result = pd.concat([all_page_result, complte_result], axis=0)

    # 将识别完成的DataFrame存入本地的csv_stag文件中
    file_name = p_coskey.split("liusang_")[-1][:-4]
    # 将原有的存csv文件删除，将新检测的结果存入这个
    # if os.path.exists(rf"{current_path}/csv_stag/{current_user}"):
    #     shutil.rmtree(rf"{current_path}/csv_stag/{current_user}")
    # else:
    #     pass
    # os.makedirs(rf"{current_path}/csv_stag/{current_user}")
    # 暂存至本地需要先在本地先创建
    excel_file_name = rf'{current_path}/csv_stag/{current_user}/{now_time}/{file_name}.xlsx'  # 文件名及路径
    if not os.path.exists(f"{current_path}/csv_stag/{current_user}/{now_time}"):
        os.makedirs(f"{current_path}/csv_stag/{current_user}/{now_time}")
    all_page_result.to_excel(excel_file_name, index=False, header=False)  # 不保存行索引
    # 上传至cos
    cos_key = f'/cv_xlsx_data/{current_user}/{now_time}/{file_name}.xlsx'
    orm_submit = upload_file(excel_file_name, key=cos_key)

    url = "http://127.0.0.1:21992/api/v1/celery-ocr-celery_update_status"
    headers = {
        'accept': 'application/json',
        'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE2OTk5NDM4MDksInN1YiI6IjEifQ.SjR_mQGx3g7xH6JgUVjOIA7kVZhWAYDh45uuDajDpOo',
        'Content-Type': 'application/json',
    }
    json_data = {
        "task_id": job_id,
        "status": "识别完成",
        "coskey": cos_key,
    }

    # json_data = json.dumps(data)
    response = requests.put(url, json=json_data, headers=headers)
    print(response.text)

    if not orm_submit:
        return {"local_result_path": excel_file_name, "cos_key": cos_key, "retu_info": []}
    return {"local_result_path": excel_file_name, "cos_key": cos_key, "retu_info": orm_submit}


@cel.task  # channel 2 recognition handle col adaptive row
def handle_col_adaptive_row_task(job_id: int,
                                 local_path: str,
                                 web_json: Optional[list] = None,
                                 p_coskey: str = None,
                                 rows: int = 2,
                                 current_user: str = None,
                                 ):
        now_time = datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')
        # 因为前端传回的是线与框坐标的混合体，因此需要先将 线，框 坐标分离
        line_coor_hs = []
        box_coor_json = []
        for json in web_json:
            if json["coor"][0][1] == json["coor"][1][1]:
                line_coor_hs.append(json["coor"][0][1])
            else:
                box_coor_json.append(json)
        # 在box_coor_json的基础上, 将同类的框以及前后次序进行处理并返回
        new_json = set_new_json(box_coor_json)

        # pdf图片的所有路径，按照顺序进行排列，以免拼接时数据顺序错误
        ready_files = sort_path(local_path, "jpg")  # 限制使用哪些类型的图片

        # 将每张图片的切片好的矩阵信息，按照位置逻辑拼接回去， 此时返回的时对应位置矩阵的DataFrame
        all_page_result = matrix_content(ready_files, new_json, rows)

        # 对所有的内容根据在DataFrame的位置进行编号，用一个列表统一防止，方便进行多线程识别
        coor_data = []
        for h in range(all_page_result.shape[0]):
            for w in range(all_page_result.shape[1]):
                tem = {}
                tem["label"] = f"info_{h}_{w}"
                tem["content"] = all_page_result.iloc[h, w]
                coor_data.append(tem)

        # 多进程写法, 将矩阵信息的DataFrame识别转换为文本的Dataframe
        # all_content_result = multiprocess(coor_data, ocr_content)

        # 循环遍历识别每个格子的内容
        all_content_result = []
        for i in coor_data:
            i["content"] = organize_rec_content(i["content"])
            all_content_result.append(i)

        # 将内容再放回DataFrame里
        for cell in all_content_result:
            coor = cell["label"].split("_")
            all_page_result.iloc[int(coor[-2]), int(coor[-1])] = cell["content"]

        # 将识别完成的DataFrame存入本地的csv_stag文件中
        file_name = p_coskey.split("liusang_")[-1][:-4]
        # 将原有的存csv文件删除，将新检测的结果存入这个
        # if os.path.exists(rf"{current_path}/csv_stag/{current_user}"):
        #     shutil.rmtree(rf"{current_path}/csv_stag/{current_user}")
        # else:
        #     pass
        # os.makedirs(rf"{current_path}/csv_stag/{current_user}")

        # 暂存至本地需要先在本地先创建
        excel_file_name = rf'{current_path}/csv_stag/{current_user}/{now_time}/{file_name}.xlsx'  # 文件名及路径
        if not os.path.exists(f"{current_path}/csv_stag/{current_user}/{now_time}"):
            os.makedirs(f"{current_path}/csv_stag/{current_user}/{now_time}")
        all_page_result.to_excel(excel_file_name, index=False, header=False)  # 不保存行索引
        # 上传至cos
        cos_key = f'/cv_xlsx_data/{current_user}/{now_time}/{file_name}.xlsx'
        orm_submit = upload_file(excel_file_name, key=cos_key)

        url = "http://127.0.0.1:21992/api/v1/celery-ocr-celery_update_status"
        headers = {
            'accept': 'application/json',
            'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE2OTk5NDM4MDksInN1YiI6IjEifQ.SjR_mQGx3g7xH6JgUVjOIA7kVZhWAYDh45uuDajDpOo',
            'Content-Type': 'application/json',
        }
        json_data = {
            "task_id": job_id,
            "status": "识别完成",
            "coskey": cos_key,
        }

        # json_data = json.dumps(data)
        response = requests.put(url, json=json_data, headers=headers)
        print(response.text)
        if not orm_submit:
            return {"code": "base64_data", "local_result_path": excel_file_name, "cos_key": cos_key, "retu_info": []}
        return {"code": "base64_data", "local_result_path": excel_file_name, "cos_key": cos_key, "retu_info": orm_submit}


@cel.task  # channel 3 recognition adaptive row and col
def adaptive_row_and_col_task(job_id: int,
                              local_path: str,
                              web_json: Optional[list] = None,
                              p_coskey: str = None,
                              rows: int = 2,
                              current_user: str = None,
                              ):
    now_time = datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')
    # pdf图片的所有路径，按照顺序进行排列，以免拼接时数据顺序错误
    ready_files = sort_path(local_path, "jpg")

    all_page = None
    # 根据处理好的图片路径挨个处理图片
    for page_num in ready_files:
        img = cv2.imread(page_num)
        # 按照不同行的表头分开进行切割，得到相应地最佳切片位置，并重新整合
        def img_to_dataframe_by_rules(img, rows):
            global web_info_send
            web_info_send = []  # 用于统计全部的表头标签，从左往右由上至下进行编号，便于合并同类列
            tem = []
            for row in range(rows):
                # 获取纵向坐标
                hs = level_line(img)
                hs.insert(0, 0)  # 线距顶端的距离； 纵向打标签要以0为开始，所以在后面加上零

                # 根据rows参数，生成一二行的参数坐标
                hang = [[i - 1, i] for i in range(1, rows + 1)]

                # 依据第一行横向坐标(ws: 行列名位置头坐标)
                ws = vertical_line(img, hs[hang[row][0]], hs[hang[row][1]])[::rows]  # 取列头数位置，只拿列名头的线坐标
                ws.append(img.shape[1])

                # 拿到以第 每类 行为基准的，同类数据所有坐标命名及其框坐标
                df_old = relation_coor_cont(hs, ws, rows, row)  # 这里的 0 指的是从第一行的顶开始编号，指的就是与一行同类的后面的同类行（按一定规律来的-两行一组）

                # 将每类第一行，即列名，单独拿出去，用于返给前端
                col_location = [{"number": int(i["image_name"].split("_")[-1]), "coor": i["image_content"]} for i in
                                df_old if
                                int(i["image_name"].split("_")[-2]) == 0]
                web_info_send.append(col_location)

                # 将image_content中的坐标信息，转换识别为文本内容
                for info in df_old:
                    content = organize_rec_content(spli_by_coordinate(img, info["image_content"]))
                    info["image_content"] = content

                # for info in df_old:
                #     content = spli_by_coordinate(img, info["image_content"])
                #     info["image_content"] = content
                #
                # # 将image_content中的坐标信息，转换识别为文本内容
                # # 多进程写法
                # pool = multiprocessing.Pool(processes=4)
                # df_old = pool.map(multi_cor, df_old)
                # pool.close()
                # pool.join()

                # 生成 df_old1 的值映射Datafram表格
                df_result = content_map(df_old)

                tem.append(df_result)
            return tem

        mid_result = img_to_dataframe_by_rules(img, rows)
        page_result = pd.concat(mid_result, axis=1)
        page_result.columns = list(range(page_result.shape[1]))

        if all_page is None:
            all_page = page_result
        else:
            all_page = pd.concat([all_page, page_result[1:]], axis=0)

    # 因为最后的自动识别完后是分别去识别的， 列名被拆散， 需要该步骤，将其拼接回去（前端传回的是坐标信息，列表组合需要自己去计算）
    # 拿到前端画的框
    line_coor_hs = []
    box_coor_json = []  # 前端画的框的集合
    for json in web_json:
        if json["type"] == 4:  # 线条
            line_coor_hs.append(json)
        elif json["type"] == 1:  # 矩形框
            box_coor_json.append(json)
        else:
            continue
    # 后台自动画线拿到的表头排序信息,如下；将其格式化
    """web_info_send原样如下，处理为字典放一个列表，number连续排序
        [[{'number': 0, 'coor': [[66, 0], [166, 64]]},
         {'number': 1, 'coor': [[1650, 0], [1872, 64]]}],
        [{'number': 0, 'coor': [[65, 64], [231, 84]]},
         {'number': 1, 'coor': [[231, 64], [355, 84]]}]]"""
    ready_col_num = []
    global web_info_send
    for i in web_info_send:
        ready_col_num.extend(i)
    for i in range(len(ready_col_num)):
        ready_col_num[i]["number"] = i

    # 开始判断画框所合并的表头信息，处理为例如：[[0, 8], [2, 9], [6, 12]]
    merge_cols = []
    for web_box in box_coor_json:
        tem = []
        for col_box in ready_col_num:
            if intersect(web_box["coor"], col_box["coor"]):
                tem.append(int(col_box["number"]))
            else:
                continue
        if tem:
            merge_cols.append(sorted(tem))

    integrate_pages_result = merge_cols_content(all_page, merge_cols)

    # 将识别完成的DataFrame存入本地的csv_stag文件中
    file_name = p_coskey.split("liusang_")[-1][:-4]
    # 将原有的存csv文件删除，将新检测的结果存入这个
    # if os.path.exists(rf"{current_path}/csv_stag/{current_user}"):
    #     shutil.rmtree(rf"{current_path}/csv_stag/{current_user}")
    # else:
    #     pass
    # os.makedirs(rf"{current_path}/csv_stag/{current_user}")

    # 直接确定结果.xlsx路径的唯一性, （后面进行周期性删除）
    # 暂存至本地需要先在本地先创建
    excel_file_name = rf'{current_path}/csv_stag/{current_user}/{now_time}/{file_name}.xlsx'  # 文件名及路径
    if not os.path.exists(f"{current_path}/csv_stag/{current_user}/{now_time}/"):
        os.makedirs(f"{current_path}/csv_stag/{current_user}/{now_time}")
    integrate_pages_result.to_excel(excel_file_name, index=False, header=False)  # 不保存行索引
    # 将xlsx结果上传至cos
    cos_key = f'/cv_xlsx_data/{current_user}/{now_time}/{file_name}.xlsx'
    orm_submit = upload_file(excel_file_name, key=cos_key)

    url = "http://127.0.0.1:21992/api/v1/celery-ocr-celery_update_status"
    headers = {
        'accept': 'application/json',
        'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE2OTk5NDM4MDksInN1YiI6IjEifQ.SjR_mQGx3g7xH6JgUVjOIA7kVZhWAYDh45uuDajDpOo',
        'Content-Type': 'application/json',
    }
    json_data = {
        "task_id": job_id,
        "status": "识别完成",
        "coskey": cos_key
    }

    # json_data = json.dumps(data)
    response = requests.put(url, json=json_data, headers=headers)
    print(response.text)

    if not orm_submit:
        return {"code": "base64_data", "local_result_path": excel_file_name, "cos_key": cos_key, "retu_info": []}

    return {"code": "base64_data", "local_result_path": excel_file_name, "cos_key": cos_key, "retu_info": orm_submit}
