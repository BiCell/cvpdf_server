import uvicorn
from fastapi import FastAPI, Depends
from tortoise.contrib.fastapi import register_tortoise
from config import settings
from core.exce.exception_handle import register_exception
from core.redis_client import register_redis
from fastapi.middleware.cors import CORSMiddleware
from tortoise import Tortoise
from utils.logger import logger, init_logger
from fastapi.staticfiles import StaticFiles
import os
import sys
import subprocess

import sentry_sdk

current_path = os.getcwd()
pdf_path = f"{current_path}/pdfs"  # 替换为实际的输出路径
output_folder = f"{current_path}/api/output_images/"  # 图片输出文件夹路径
runs_folder = f"{current_path}/api/runs/"  # 图片输出文件夹路径
if not os.path.exists(pdf_path):
  os.makedirs(pdf_path)
  print(f"文件夹 {pdf_path} 创建成功")

if not os.path.exists(output_folder):
  os.makedirs(output_folder)
  print(f"文件夹 {output_folder} 创建成功")

if not os.path.exists(runs_folder):
  os.makedirs(runs_folder)
  print(f"文件夹 {runs_folder} 创建成功")

app = FastAPI(
    debug=settings.APP.DEBUG,
    title=settings.APP.TITLE,
    description=settings.APP.DESCRIPTION,
    docs_url=settings.APP.DOCS_URL,
    redoc_url=settings.APP.REDOC_URL,
)


# 初始化日志
init_logger()

# # debug分析工具
# if settings.APP.DEBUG:
#     from utils.debug_toolbar.middleware import DebugToolbarMiddleware
#
#     app.add_middleware(
#         DebugToolbarMiddleware,
#         panels=["utils.debug_toolbar.panels.tortoise.TortoisePanel"],
#     )
#     logger.info("Debug模式已打开！Debug toolbar 加载完成！")

# 跨域设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册捕获全局异常
register_exception(app)

#设置静态图片位置
app.mount("/static", StaticFiles(directory="static"), name="static")

# 请求拦截
# register_auth_mw(app)

# 全局的ORM注册
TORTOISE_ORM = {
    "connections": {
        "postgresql": f"postgres://"
                      f"{settings.POSTGRESQL.USER}:"
                      f"{settings.POSTGRESQL.PASSWORD}@"
                      f"{settings.POSTGRESQL.HOST}:"
                      f"{settings.POSTGRESQL.PORT}/"
                      f"{settings.POSTGRESQL.DATABASE}"
    },
    "apps": {
        "cv": {
            # models对应上面创建的models.py
            "models": [
                "models",
                "aerich.models",
                "casbin_tortoise_adapter",
            ],
            "default_connection": "postgresql",
        },
    },
    'use_tz': False,
    'timezone': 'Asia/Shanghai'
}

register_tortoise(
    app,
    TORTOISE_ORM,
    generate_schemas=True
)

# 注册redis
# register_redis(app)

# 设置默认连接的b1，如果注释掉数据库2和bi，这里也需要将下面默认的注释掉。
Tortoise.init_models(["models"], "cv")
from api import routers

for router in routers:
    app.include_router(router, prefix=settings.APP.API_VERSION)

def start_celery_worker():
    """启动 Celery worker（后台进程），日志追加写入根目录 celery.log"""
    celery_log_path = os.path.join(current_path, "celery.log")
    celery_log = open(celery_log_path, "a", encoding="utf-8")
    cmd = [
        sys.executable, "-m", "celery",
        "-A", "celery_tasks",
        "worker",
        "-l", "info",
        "-P", "eventlet",
        "-f", celery_log_path
    ]
    subprocess.Popen(cmd, stdout=celery_log, stderr=celery_log)
    logger.info(f"Celery worker 已启动，日志追加写入: {celery_log_path}")


if __name__ == "__main__":
    start_celery_worker()
    uvicorn.run('main:app', host='0.0.0.0', port=21992)  #, reload=True
