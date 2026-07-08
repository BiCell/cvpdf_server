from config import settings
import urllib.request
from core.sdk.tencent_cloud import get_cos, get_sts
import os

current_path = os.getcwd()
output_path = f"{current_path}/pdfs/output.pdf"  # 替换为实际的输出路径


def get_pdf(P_coskey: str, output_path):
    client = get_cos()
    url = client.get_presigned_url(
      Method='GET',
      Bucket=settings.TENCENT.COS.BUCKET,
      Key=P_coskey,
      Expired=60 * 60  # 过期时间请根据自身场景定义
    )
    try:
        response = urllib.request.urlopen(url)
    except Exception as e:
        return {"statu": str(e), "code": "400"}
    data = response.read()
    with open(output_path, "wb") as file:
        file.write(data)
    return {"statu": "successes", "code": "200"}
