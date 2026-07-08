from qcloud_cos.cos_exception import CosClientError, CosServiceError
from fastapi import APIRouter, Depends
from core.auth.base import get_current_active_user
from core.response import ResultResponse
from utils.model_tools.donwload_pdf import get_pdf
import fitz
from PIL import Image
import os
import base64
from typing import Optional
from utils.model_tools.opencv_split import LineSplit, Case1ContentSplit, Case1LineSplit
import cv2
from config import settings
from .front_json import base_dict
from models import AdminUser
import shutil
from utils.cv_function import sort_path  # 自定义封装的cv处理函数
from core.sdk.tencent_cloud import get_cos
import uuid
import datetime


async def upload_file(file_path, key):
   client = get_cos()
   response=[]
   for i in range(0, 10):
     try:
       response = client.upload_file(
         Bucket=settings.TENCENT.COS.BUCKET,
         Key=key,
         LocalFilePath=file_path),
     except CosClientError or CosServiceError as e:
       print(e)
   return response


current_path = os.getcwd()
# pdf_path = f"{current_path}/pdfs/output.pdf"  # 替换为实际的输出路径
output_folder = f"{current_path}/api/output_images/"  # 图片输出文件夹路径

pdf_to_image_router = APIRouter(
  prefix="/pdf2image",
  tags=["pdf转image"],
  dependencies=[Depends(get_current_active_user)]
)

@pdf_to_image_router.post(
  "",
  summary='put a PDF',
  name='put a PDF',
  response_model=ResultResponse[dict]
)
async def pdf_to_image(
    P_coskey: Optional[str] = None,
    local_path: Optional[str] = None,
    channel: str = None,
    case: str = "case2",
    cloumns_channel: Optional[int] = None,
    current_user: AdminUser = Depends(get_current_active_user)
) -> ResultResponse[dict]:
    current_user = current_user.username

    # 校验：必须提供 P_coskey 或 local_path 其中之一
    if not P_coskey and not local_path:
        return ResultResponse[dict](result={"err": "必须提供 P_coskey（COS方式）或 local_path（直接上传方式）"}, code="400")
    if P_coskey and local_path:
        return ResultResponse[dict](result={"err": "P_coskey 和 local_path 只能提供其中之一"}, code="400")

    # 定义时间戳，融入路径，保证pdf文件存放的唯一性
    now_time = datetime.datetime.now().strftime('%Y-%m-%d-%H-%M-%S')

    # 临时存放pdf文件
    pdf_path = fr"{current_path}/pdfs/{current_user}/{now_time}_output.pdf"
    if os.path.exists(fr"{current_path}/pdfs/{current_user}/"):
        shutil.rmtree(fr"{current_path}/pdfs/{current_user}/")
    os.makedirs(fr"{current_path}/pdfs/{current_user}/")

    # 临时存放pdf图片（因为时间命名了一个文件夹，所以一定在开始就定死，图片要放一起）
    current_images_path = fr"{output_folder}/{current_user}/{now_time}/"
    if os.path.exists(current_images_path):
        shutil.rmtree(current_images_path)
    os.makedirs(current_images_path)
    print(current_images_path)

    # 根据传入参数决定使用哪种方式获取 PDF
    if local_path:
        # 直接接口上传方式：使用本地文件
        if not os.path.exists(local_path):
            return ResultResponse[dict](result={"err": f"本地文件不存在: {local_path}"}, code="400")
        import shutil as sh
        sh.copy(local_path, pdf_path)
        print(f"使用本地文件: {local_path}")
    else:
        # COS 方式：从 COS 下载 PDF
        status = get_pdf(P_coskey, pdf_path)
        if status["code"] == "400":
            return ResultResponse[dict](result={"err": status["statu"]}, code="400")
        print(f"从 COS 下载文件: {P_coskey}")

    pdf = fitz.open(pdf_path)
    for page_num in range(len(pdf)):
        page = pdf[page_num]
        pix = page.get_pixmap(dpi=160)
        # 定义唯一性的文件夹，用来存放pdf转为的图片
        image_path = fr"{current_images_path}/page_{page_num}.jpg"

        print([pix.width, pix.height])  # 控制图片输出大小
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.save(image_path)
    pdf.close()


    # 线上coskey存储位置
    cos_key_base = f"/cv_images_data/{current_user}/{now_time}"
    # 通道1
    if channel == "channel1":
        pages_urls = []
        ready_files = sort_path(current_images_path, "jpg")
        for num, path in enumerate(ready_files):
            file_name = "page_" + str(num)
            cos_key = f'{cos_key_base}/{file_name}.jpg'
            orm_submit = await upload_file(path, key=cos_key)  # 上传本地文件到coskey
            if not orm_submit:
                raise ResultResponse[dict](message="图片上传失败", result={})
            # 将coskey转为url
            client = get_cos()
            url = client.get_presigned_url(
                Method='GET',
                Bucket=settings.TENCENT.COS.BUCKET,
                Key=cos_key,
                Expired=60 * 60  # 过期时间请根据自身场景定义
            )
            pages_urls.append(url)
        return ResultResponse[dict](code="200", result={"local_path": current_images_path, "pages_url": pages_urls})
    # 通道2
    elif channel == "channel2":
        # 选择一张图片给前端预渲染
        img = cv2.imread(fr"{current_images_path}/page_0.jpg")
        sp = img.shape
        # case1不带背景颜色即纯白， case2带灰色背景颜色
        if case == "case1":
            # 获取表三段式信息
            rect_x = Case1LineSplit(img)  #, exclud_last
            # 获取文本区域切割线
            text_rect_x = Case1ContentSplit(img, rect_x)
            cropped_image = False
            axis_josn = []
        else:
            # 这为case2的情况，以灰色背景进行分割（）
            text_rect_h = LineSplit(img, filename="page_1")
            axis_josn = []
            for i in range(len(text_rect_h)):
                tem = base_dict([0, text_rect_h[i]], [sp[1], text_rect_h[i]], color="blue")
                axis_josn.append(tem)

        # 前端预渲染 => 编码化图片 + 格式化坐标
        try:
            with open(fr"{current_images_path}/page_0.jpg", "rb") as image_file:
                # 读取图片文件的二进制数据
                image_data = image_file.read()
                # 将图片数据转换为 base64 编码
                base64_data = base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            return ResultResponse[dict](result={"err": str(e)}, code="400")
        return ResultResponse[dict](code="200", result={"img": base64_data, "axis": axis_josn, "P_coskey": P_coskey,
                                                        "local_path": current_images_path})
    # 通道3
    elif channel == "channel3":

        # 选择一张图片给前端预渲染
        img = cv2.imread(fr"{current_images_path}/page_0.jpg")
        sp = img.shape
        # case1不带背景颜色即纯白， case2带灰色背景颜色
        if case == "case1":
            # 获取表三段式信息
            rect_x = Case1LineSplit(img)  # , exclud_last
            # 获取文本区域切割线
            text_rect_x = Case1ContentSplit(img, rect_x)
            cropped_image = False
            axis_josn = []
        else:
            # 这为case2的情况，以灰色背景进行分割（）
            text_rect_h = LineSplit(img, filename="page_1")
            axis_josn = []
            for i in range(len(text_rect_h)):
                tem = base_dict([0, text_rect_h[i]], [sp[1], text_rect_h[i]], color="blue")
                axis_josn.append(tem)

        # 前端预渲染 => 编码化图片 + 格式化坐标
        try:
            with open(fr"{current_images_path}/page_0.jpg", "rb") as image_file:
                # 读取图片文件的二进制数据
                image_data = image_file.read()
                # 将图片数据转换为 base64 编码
                base64_data = base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            return ResultResponse[dict](result={"err": str(e)}, code="400")
        return ResultResponse[dict](code="200", result={"img": base64_data, "axis": axis_josn, "P_coskey": P_coskey,
                                                        "local_path": current_images_path})

        # if cloumns_channel:
        #   text_rect_y = []
        #   y_lable = await ThoroughfareTable.filter(is_deleted=False, id=cloumns_channel).first().values("y_lable")
        #   if not y_lable.get("y_lable"):
        #     return ResultResponse[dict](result={"err": "Not Found The Item"}, code="400")
        #   # y_lable = json.loads(y_lable.get("y_lable"))
        #   for item in y_lable.get("y_lable"):
        #     if item["strokeStyle"] == "red":
        #       text_rect_y.append(item["coor"][0][0])
        #   if case == "case1":
        #     axis_josn = case1_rect_y_josn(text_rect_x, text_rect_y, rect_x)
        #   else:
        #     axis_josn = rect_y_josn(text_rect_x, text_rect_y)

        # else:
        # if case == "case1":
        #     # text_rect_y = Case1CloumnsSplit(img, rect_x)
        #     axis_josn = case1_rect_x_y_josn(text_rect_x, sp, rect_x)  # , text_rect_y
        # else:
        #     # text_rect_y = ColumnSplit(cropped_image)
        #     axis_josn = rect_x_y_josn(text_rect_x, sp)  # , text_rect_y


        # return ResultResponse[dict](result={"img": base64_data, "axis": axis_josn, "P_coskey": P_coskey}, code="200")
    else:
        return ResultResponse[dict](code="200", message="没有对应通道",
                                    result={"img": [], "axis": [], "P_coskey": [], "local_path": []})



@pdf_to_image_router.get(
  "-func-test-upload",
  summary='function test upload pdf images',
  name='function test upload pdf images',
  response_model=ResultResponse[dict]
)
async def func_test(
                    current_user: AdminUser = Depends(get_current_active_user),
                    ) -> ResultResponse[dict]:
    username = current_user.username

    cos_paths = []
    # 每次调用都会在以前的顺序位置往下进行，  达到断续续的进行页面处理
    ready_files = sort_path(output_folder, "jpg")  # 限制使用哪些类型的图片
    for path in ready_files:
        cos_key = f'/{username}/{str(uuid.uuid4()).replace("-","")}/{os.path.basename(path)}'
        # 遍历所有图片的路径，拼凑
        cos_key_submit = await upload_file(path, key=cos_key)
        cos_paths.append(cos_key_submit)
        page = os.path.basename(path).split(".")[0]
        if not cos_key_submit:
            raise ResultResponse[dict](message="图片上传失败", result={"cos_keys": f"{cos_key}", "page_num": page})
    return ResultResponse[dict](result={"cos_keys": cos_paths})
