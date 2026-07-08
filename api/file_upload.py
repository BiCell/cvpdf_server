from fastapi import APIRouter, UploadFile, File, Depends
from core.auth.base import get_current_active_user
from models import AdminUser
from core.response import ResultResponse
from config import settings
import os
import shutil
from datetime import datetime
from typing import Optional

file_router = APIRouter(prefix="/file", tags=["文件上传"])

UPLOAD_ROOT = "pdfs"


@file_router.get(
    "/upload-mode",
    summary="获取支持的文件上传方式",
    name="获取支持的文件上传方式",
    response_model=ResultResponse[dict]
)
async def get_upload_mode() -> ResultResponse[dict]:
    """
    返回当前后端支持的文件上传方式。
    前端可根据此接口判断使用 COS 还是直接接口上传。
    default_mode 从 config/dev.toml 的 FILE_UPLOAD.MODE 读取。
    """
    current_mode = settings.FILE_UPLOAD.MODE
    return ResultResponse[dict](result={
        "supported_modes": ["cos", "direct"],
        "default_mode": current_mode,
        "description": {
            "cos": "通过腾讯云 COS 传递文件（需配置 COS 密钥和 Bucket）",
            "direct": "通过接口直接上传文件到服务器本地（无需 COS）"
        }
    })


@file_router.post(
    "/upload-pdf",
    summary="直接上传 PDF 文件",
    name="直接上传 PDF 文件",
    response_model=ResultResponse[dict]
)
async def upload_pdf_direct(
    file: UploadFile = File(...),
    current_user: AdminUser = Depends(get_current_active_user)
) -> ResultResponse[dict]:
    """
    直接通过接口上传 PDF 文件到服务器本地。
    返回本地文件路径，后续调用 pdf2image 接口时可传入 local_path 参数。
    """
    username = current_user.username
    now = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    save_dir = f"{UPLOAD_ROOT}/{username}/{now}"
    os.makedirs(save_dir, exist_ok=True)

    # 清理文件名中的特殊字符
    safe_filename = file.filename.replace(" ", "_").replace("/", "_")
    file_path = f"{save_dir}/{safe_filename}"

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    file_size = os.path.getsize(file_path)

    return ResultResponse[dict](result={
        "local_path": file_path,
        "filename": safe_filename,
        "size_bytes": file_size,
        "size_mb": round(file_size / 1024 / 1024, 2)
    })