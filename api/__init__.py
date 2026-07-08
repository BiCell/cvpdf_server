from .admin_user import admin_user_router
from .casbin import admin_role_router, admin_casbin_object_router, admin_casbin_action_router, admin_casbin_router
from .login import login_router
from .user import user_router
from .cos import cos_token_router
from .thoroughfare import thoroughfare_table_router, run_history_router, case_example_router
from .pdf_transform import pdf_to_image_router
from .slice_image import slice_image_router
from .test import test_router
from .json_storage import json_operate_router
from .celery_slice_image import celery_slice_image_router
from .file_upload import file_router

routers = [
  admin_user_router,
  login_router,
  user_router,
  cos_token_router,
  admin_role_router,
  admin_casbin_object_router,
  admin_casbin_action_router,
  admin_casbin_router,
  thoroughfare_table_router,
  pdf_to_image_router,
  slice_image_router,
  case_example_router,
  run_history_router,
  test_router,
  json_operate_router,
  celery_slice_image_router,
  file_router,
]
