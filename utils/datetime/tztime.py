# -*- coding: utf-8 -*-
# @Author   : zy
# @Time     : 2023/6/13 23:19
# @File     : tztime.py
# @Project  : cv


# 获取上海时间
from datetime import datetime
import pytz
import time


def get_sh_tz_time():
    # # 创建时区对象
    # tz = pytz.timezone('Asia/Shanghai')
    # 获取当前时间
    # now = datetime.now(tz)

    # # 获取utc时间
    # utc_dt = datetime.utcnow()

    utc_dt = time.time()

    # 计算与 UTC 时间的偏移量（以秒为单位）
    utc_offset = 8 * 3600

    # 计算本地时间戳
    local_ts = utc_dt + utc_offset

    # 转换为 datetime 对象
    local_dt = datetime.fromtimestamp(local_ts)


    # 输出上海时间
    # print(now)
    return local_dt
