from celery import Celery
from datetime import timedelta
from config import settings

# ===========================异步调度任务=============================#
cel = Celery('celery_cv',
             broker=settings.REDIS.BROKER,    # 任务所放位置
             backend=settings.REDIS.BACKEND,   # 结果存放位置
             # 包含以下两个任务文件，去相应的py文件中找任务，对多个任务做分类
             include=['celery_tasks.task_channel',
                      'celery_tasks.task_get_result'
                      ])

# 时区
cel.conf.timezone = 'Asia/Shanghai'
# 是否使用UTC
cel.conf.enable_utc = False

# 消除 Celery 6.0+ 的 broker_connection_retry 警告
cel.conf.broker_connection_retry_on_startup = True

# Celery 日志格式配置（避免括号问题）
cel.conf.worker_log_format = '[%(asctime)s: %(levelname)s/%(processName)s] %(message)s'
cel.conf.worker_task_log_format = '[%(asctime)s: %(levelname)s/%(processName)s] [%(task_name)s(%(task_id)s)] %(message)s'

# ========================定时任务调度=================================#
cel.conf.beat_schedule = {  # beat_schedule 定时任务相关的调度器
    # 名字随意命名======>每一个建都是一个定时任务的名称
    'add-every-10-seconds': {  # 这里面的参数不能随意更改
        # 执行tasks1下的test_celery函数（路径）
        'task': 'celery_tasks.task_get_result.get_result_by_id',
        # 每隔2秒执行一次
        # 'schedule': 1.0,  # 直接加数字就是为 秒
        # 'schedule': crontab(minute="*/1"),  # crontab定时函数，里面指的是”每一分钟“
        'schedule': timedelta(seconds=6),  # 效果与直接加数字相似，但是timedelta函数更丰富，里面有秒，周..
        # 传递参数
        'args': ()
    },
    # 'add-every-12-seconds': {
    #     'task': 'celery_tasks.task01.send_email',
    #     每年4月11号，8点42分执行
    #     'schedule': crontab(minute=42, hour=8, day_of_month=11, month_of_year=4),
    #     'args': ('张三',)
    # },
}

# celery -A celery_tasks worker -l info -P eventlet
# -P eventlet   在启动并发的时候需要eventlet模块去开协程模块，这是一个指示性命令，不加他会自己去找（但是在window中一定要指示，不然会报错）
