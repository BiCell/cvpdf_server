from utils.fastapi_crudrouter import TortoiseCRUDRouter
from models import ThoroughfareTable, CaseExample, RunHistory
from fastapi import Depends
from core.auth.base import get_current_active_user
from schemas import ThoroughfareTableUpdate, ThoroughfareTableCreateBase, ThoroughfareTableOut, \
                                      CaseExampleUpdate, CaseExampleCreateBase, CaseExampleOut, \
                                      RunHistoryUpdate, RunHistoryCreateBase, RunHistoryOut

thoroughfare_table_router = TortoiseCRUDRouter(
  db_model=ThoroughfareTable,
  list_schema=ThoroughfareTableOut,
  # detail_schema=DataFilesGovernOutListDetail,
  create_schema=ThoroughfareTableCreateBase,
  update_schema=ThoroughfareTableUpdate,
  prefix="/thoroughfare",
  tags=["列坐标切割通道"],
  get_all_route=[Depends(get_current_active_user)],
  get_one_route=[Depends(get_current_active_user)],
  create_route=[Depends(get_current_active_user)],
  update_route=[Depends(get_current_active_user)],
  delete_one_route=[Depends(get_current_active_user)],
)


run_history_router = TortoiseCRUDRouter(
  db_model=CaseExample,
  list_schema=CaseExampleOut,
  # detail_schema=DataFilesGovernOutListDetail,
  create_schema=CaseExampleCreateBase,
  update_schema=CaseExampleUpdate,
  prefix="/CaseExample",
  tags=["表格样式展示"],
  get_all_route=[Depends(get_current_active_user)],
  get_one_route=[Depends(get_current_active_user)],
  create_route=[Depends(get_current_active_user)],
  update_route=[Depends(get_current_active_user)],
  delete_one_route=[Depends(get_current_active_user)],
)

case_example_router = TortoiseCRUDRouter(
  db_model=RunHistory,
  list_schema=RunHistoryOut,
  # detail_schema=DataFilesGovernOutListDetail,
  create_schema=RunHistoryCreateBase,
  update_schema=RunHistoryUpdate,
  prefix="/RunHistory",
  tags=["识别Excel历史记录"],
  get_all_route=[Depends(get_current_active_user)],
  get_one_route=[Depends(get_current_active_user)],
  create_route=[Depends(get_current_active_user)],
  update_route=[Depends(get_current_active_user)],
  delete_one_route=[Depends(get_current_active_user)],
)
