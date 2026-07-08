# 本地 Redis 配置说明

## 概述

本项目使用 Redis 作为 Celery 的消息中间件（Broker）和结果存储（Backend），同时也作为直接的 Redis 客户端使用。

---

## 安装位置

```
D:\Redis\
```

---

## 启动命令

在 Redis 安装目录下执行：

```cmd
redis-server.exe redis.windows.conf
```

**说明**：
- `redis-server.exe`：Redis 服务端可执行文件
- `redis.windows.conf`：Windows 版配置文件（包含 Windows 特定的设置）

启动成功后，命令行会显示类似以下信息：

```
[12345] 06 Jul 00:43:12.000 # Server started, Redis version 3.0.504
[12345] 06 Jul 00:43:12.000 * The server is now ready to accept connections on port 6379
```

---

## 连接信息

| 项目 | 值 | 说明 |
|------|----|------|
| **Host** | `127.0.0.1` | 本地回环地址 |
| **Port** | `6379` | Redis 默认端口 |
| **Password** | 无 | 本地调试未设置密码 |

---

## 项目中的 Redis 使用配置

配置文件：`config/dev.toml`

```toml
# Redis 配置（供 Celery + 直接 Redis 客户端使用）
REDIS.HOST = "127.0.0.1"
REDIS.PORT = 6379
REDIS.DB = 0
REDIS.BROKER = "redis://127.0.0.1:6379/2"
REDIS.BACKEND = "redis://127.0.0.1:6379/3"
```

### 各配置项说明

| 配置项 | 值 | 用途 |
|--------|----|------|
| `REDIS.HOST` | `127.0.0.1` | Redis 服务器地址 |
| `REDIS.PORT` | `6379` | Redis 端口 |
| `REDIS.DB` | `0` | 直接 Redis 客户端使用的数据库编号 |
| `REDIS.BROKER` | `redis://127.0.0.1:6379/2` | Celery Broker（任务队列） |
| `REDIS.BACKEND` | `redis://127.0.0.1:6379/3` | Celery Backend（结果存储） |

---

## 代码中使用方式

### 1. Celery 任务队列（Broker / Backend）

文件：`celery_tasks/celery.py`

```python
from config import settings

cel = Celery('celery_cv',
             broker=settings.REDIS.BROKER,
             backend=settings.REDIS.BACKEND,
             include=['celery_tasks.task_channel',
                      'celery_tasks.task_get_result'])
```

- **Broker (db=2)**：存放待执行的任务
- **Backend (db=3)**：存放任务执行结果

### 2. 直接 Redis 客户端

文件：`core/redis_client.py` 和 `api/slice_image.py`

```python
import redis
from config import settings

r = redis.Redis(
    host=settings.REDIS.HOST,
    port=settings.REDIS.PORT,
    db=settings.REDIS.DB
)
```

---

## 常用 Redis 命令

启动后，可在另一个命令行窗口使用 `redis-cli` 进行测试：

```cmd
# 测试连接
redis-cli ping
# 期望返回：PONG

# 查看所有 key
redis-cli keys *

# 切换到 db=2 查看 Celery 任务
redis-cli -n 2 keys *

# 切换到 db=3 查看任务结果
redis-cli -n 3 keys *

# 清空指定数据库
redis-cli -n 2 flushdb
redis-cli -n 3 flushdb
```

---

## 注意事项

### 1. Windows 版 Redis 限制

- 当前使用的是 Microsoft 维护的 Windows 版 Redis（最后版本 3.0.504）
- 已停止维护，仅建议用于**本地开发调试**
- 生产环境建议使用 Linux + Docker 部署 Redis

### 2. 数据库编号说明

| 数据库 | 用途 | 说明 |
|--------|------|------|
| `db=0` | 直接 Redis 客户端 | `api/slice_image.py` 中使用 |
| `db=2` | Celery Broker | 存放待执行任务 |
| `db=3` | Celery Backend | 存放任务执行结果 |

**注意**：Redis 默认有 16 个数据库（0-15），本项目只使用了 0、2、3。

### 3. 配置文件

- `redis.windows.conf`：Windows 专用配置文件
- 如需修改端口、密码、持久化策略等，可编辑此文件后重启 Redis

---

## 故障排查

### Redis 无法启动

1. 检查端口 6379 是否被占用：
   ```cmd
   netstat -ano | findstr :6379
   ```
2. 以管理员身份运行命令行
3. 确认 `redis.windows.conf` 文件存在于当前目录

### Celery 连接失败

1. 确认 Redis 已启动（`redis-cli ping` 返回 `PONG`）
2. 检查 `config/dev.toml` 中的 Redis 配置是否正确
3. 查看 `celery.log` 日志文件中的连接错误信息

### 数据未持久化

Windows 版 Redis 默认可能未开启持久化，如需保存数据，可在 `redis.windows.conf` 中配置：

```
save 900 1
save 300 10
save 60 10000
```

---

## 相关文件

- `config/dev.toml` - Redis 连接配置
- `celery_tasks/celery.py` - Celery 初始化
- `core/redis_client.py` - Redis 客户端注册
- `api/slice_image.py` - 直接使用 Redis 的示例
- `celery.log` - Celery 运行日志（包含 Redis 连接信息）

---

*文档生成时间：2026-07-06*
*维护者：根据项目实际部署情况自动生成*