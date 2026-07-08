from utils.cvtool.paddleocr import PaddleOCR
import os
import glob
import pandas as pd
import tqdm
import shutil


# 获取根目录的路径
current_path = os.getcwd()
async def ocr_detec(filename:str=None, col_num:int=2, start_hang:int=3):

    ocr = PaddleOCR(use_angle_cls=True, lang='ch')  # 中英文识别
    # 指定文件夹路径(以绝对路径的基准进行的)
    # folder_path = fr'{path}\runs'
    folder_path = rf"{current_path}\api\runs"
    # folder_path = r'C:\Users\35040\Desktop\ocr\images'
    ############################################################
    def get_image_paths(folder_path):
        """将图片的路径和名称对应存储"""
        image_names = []
        image_paths = []
        # 使用 glob 模块匹配指定文件夹下的所有图片文件
        pattern = os.path.join(folder_path, '*.jpg')  # 修改为你需要的图片格式
        for image_path in glob.glob(pattern):
            # 按序保存图片路径
            image_paths.append(image_path)
            # 按序保存图片名
            image_path = image_path.split('.')[-2]
            image_name = os.path.basename(image_path)
            image_names.append(image_name)
        return image_paths, image_names

    # 获取图片路径列表
    image_paths, image_names = get_image_paths(folder_path)
    #       page_1_0_0.jpg


    # 将每一页的对应数据拿出来分类存储
    # {"page1":[{"page_1_0_0":"path1"},
    #           {"page_1_0_1":"path2"}],
    #  "page2":[{"page_1_0_0": "path1"},
    #           {"page_1_0_1": "path2"}]
    #  }
    exist_page = {}
    for img_path, image_name in zip(image_paths, image_names):
        page = image_name.split('_')[1]
        page_now = "page" + page
        if page_now not in exist_page.keys():
            exist_page[page_now] = []
            exist_page[page_now].append({image_name: img_path})
        else:
            exist_page[page_now].append({image_name: img_path})


    # 将每个path里的内容进行识别并将exist_page里面的内容保存为
    #{"page1":[{"image_name": "page_1_0_0", "image_content":"content2"},
    #          {"image_name": "page_1_0_1", "image_content":"content3"}],
    # "page2":[{"image_name": "page_1_0_0", "image_content":"content2"},
    #          {"image_name": "page_1_0_1", "image_content":"content3"}]
    # }
    exist_count_page = {}
    for page in exist_page.keys():
        page_result = []

        page_content = exist_page[page]
        for con in page_content:
            content_join = []  # 暂存当个图片中的所有信息
            tem = {}
            tem["image_name"] = list(con.keys())[0]
            img_path = list(con.values())[0]
            content = ocr.ocr(img_path, cls=True)  # 将路径变为识别后的内容
            if content[0]:
                unit = []
                for i in content[0]:
                    unit.append(i[1][0])
                join_text = " ".join(unit)
            else:
                join_text = " "
            tem["image_content"] = join_text
            page_result.append(tem)
        exist_count_page[page] = page_result


    #########################################################
    # {"image_name": "page_1_0_0", "image_content":"content2"}
    colums = None  # 用来暂存列名，因为所有页都有列名，只需要拿到一个列名即可
    exist_splic_page = {}
    result_data = None
    for page in exist_count_page.keys():
        base_name = "page_" + page[4:]
        # 将传进来的每页根据位置拼接内容
        page_content = exist_count_page[page]

        df = pd.DataFrame(page_content)
        # 获取每个页面的坐标
        a = [i["image_name"] for i in page_content]
        # todo:将坐标直接生成，我做的有点麻烦
        img = []
        hig = [int(i.split("_")[-2]) for i in a if "last" not in i]  # 找到最大的纵坐标
        for len in range(max(hig) + 1):
            hang = [i for i in a if i.split("_")[-2] == str(len)]  # 取出每一个纵轴对应的横轴数
            ass = {int(i.split("_")[-1]): i for i in hang}
            hang_new = [ass[k] for k in sorted(ass.keys())]
            img.append(hang_new)
        coordinate = pd.DataFrame(img)  # 坐标表单对应信息
        # 获取宽高, 根据坐标对其中的坐标，对内容进行填充
        h = coordinate.shape[0]  # 有多少行
        w = coordinate.shape[1]  # 有多少列
        for i in range(h):
            for j in range(w):
                addr = base_name+"_"+str(i)+"_"+str(j)
                addr_page_content = [i["image_content"] for i in page_content if addr == i["image_name"]]
                if addr_page_content:
                    if addr_page_content[0]:
                        coordinate.iloc[i, j] = addr_page_content[0]    # todo:此处与上一版有所不同，需注意addr_page_content[0][0]
                    else:
                        coordinate.iloc[i, j] = ""
                else:
                    coordinate.iloc[i, j] = ""

        if colums is None:
            colums = coordinate[:col_num]
        coordinate = coordinate[col_num:]
        print(f"这是{page}的内容\n", coordinate)
        # coordinate = coordinate.to_dict()
        if result_data is None:
            result_data = coordinate
        else:
            result_data = pd.concat([result_data, coordinate], axis=0, sort=False, ignore_index=True).reset_index(drop=True)  # axis=0才是竖着拼接
    # 将最后内容合并的结果与列名再拼接一起
    result_data = pd.concat([colums, result_data], axis=0, sort=False, ignore_index=True).reset_index(drop=True)


    # 接口新增须填参数： 列名分了几行显示；从第几行开始是值
    # col_num = 2  # 列名分了几行显示
    # start_hang = 3  # 从第几行开始是值

    h_num = result_data.shape[0]  # 有多少行
    # 将最终的dataframe按照列名所占行进行分组拼接

    star = start_hang - 1  # 为了适应人判断是第几行的习惯，
    head_num = list(range(star, h_num, col_num))   # 按照索引进行计数

    if (result_data.shape[0] - col_num) % col_num != 0:  # todo：这里的判断逻辑有点问题，只要给的行与列是一一对应的，就肯定内容得行数是col_num的整数倍
        print("内容与列的数量未对上")
    # 将内容拼接回原样
    def concat_s(star, num, result_data):   # star:开启列； num:行显示数
        lie = None
        for n in range(num):
            st = result_data.iloc[star + n, :]
            if lie is None:
                lie = st
            else:
                lie = pd.concat([lie, st])
        return pd.DataFrame(lie).T
    # 拼接内容
    tem = None
    for i in head_num:
        step = concat_s(i, col_num, result_data)  # 这里拼接时，会result_data这个的列名部分规避掉
        if tem is None:
            tem = step
        else:
            tem = pd.concat([tem, step])

    result_val = tem
    # 将前面几行的列名也拼接回原样
    col_name = concat_s(0, col_num, colums)
    col_name.columns = range(col_name.shape[1])  # 将列名的列名重置为顺序数字显示
    # result_val，将列名和内容进行拼接
    result_val.columns = range(result_val.shape[1])
    result_data = pd.concat([col_name, result_val], axis=0).reset_index(drop=True)
    # 删除里面的整行都是空值的，整列都是空值的；  注意空值可能有两种显示情况“”；“ ”
    nan_value = float("NaN")
    result_data.replace("", nan_value, inplace=True)     # 将所有的空值全部替换成values
    result_data.replace(" ", nan_value, inplace=True)
    result_data.dropna(how='all', axis=1, inplace=True)  # 删整空列
    result_data.dropna(how='all', axis=0, inplace=True)  # 删整空行

    # 将result_data     中得奇数行拿出来，拼接在剩余的偶数行右边，原有逻辑
    # result_data_odd = result_data[[i%2==0 for i in range(result_data.shape[0])]].reset_index(drop=True)  # 偶数行， 并将索引从新编号
    # result_data_even = result_data[[i%2==1 for i in range(result_data.shape[0])]].reset_index(drop=True)  # 奇数行， 并将索引从新编号
    # result_data = pd.concat([result_data_odd, result_data_even], axis=1, sort=False, ignore_index=True).reset_index(drop=True)  # 横向拼接， 并将列名进行忽略，并从新编号

    # 保存 DataFrame 为 Excel 文件
    # file_name = folder_path.split("\\")[-1]+'_result'
    file_name = filename
    # 将原有的存csv文件删除，将新检测的结果存入这个
    if os.path.exists(rf"{current_path}/csv_stag"):
        shutil.rmtree(rf"{current_path}/csv_stag")
    else:
        pass
    os.mkdir(rf"{current_path}/csv_stag")

    excel_file_name = rf'{current_path}/csv_stag/{file_name}.xlsx'  # 文件名及路径
    result_data.to_excel(excel_file_name, index=False, header=False)  # 不保存行索引
    return excel_file_name
