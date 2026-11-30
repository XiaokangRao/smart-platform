
import os

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Query
from influxdb_client import InfluxDBClient

# 读取 shm-api/.env
load_dotenv(
    os.path.join(os.path.dirname(__file__), "..", ".env")
)

INFLUX_URL = os.getenv("INFLUX_URL")
INFLUX_TOKEN = os.getenv("INFLUX_TOKEN")
INFLUX_ORG = os.getenv("INFLUX_ORG", "lu")
INFLUX_BUCKET = os.getenv("INFLUX_BUCKET", "shm")

router = APIRouter(
    prefix="/api/acceleration",
    tags=["Acceleration"],
)


@router.get("")
def get_acceleration(
    minutes: int = Query(
        default=15,
        ge=1,
        le=10080,
        description="查询最近多少分钟的数据",
    ),
    node: str = Query(
        default="1",
        description="传感器节点编号",
    ),
    limit: int = Query(
        default=2000,
        ge=1,
        le=10000,
        description="最多返回的时间点数量",
    ),
):
    """查询指定节点最近一段时间的三轴加速度数据。"""

    if not INFLUX_URL or not INFLUX_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="InfluxDB configuration is missing",
        )

    # 转义字符串，避免 node 参数破坏 Flux 查询语句
    safe_node = node.replace("\\", "\\\\").replace('"', '\\"')

    # Flux 查询：将 acc_x、acc_y、acc_z 合并为同一行
    flux_query = f'''
    from(bucket: "{INFLUX_BUCKET}")
        |> range(start: -{minutes}m)
        |> filter(fn: (r) =>
            r["_measurement"] == "imu" and
            (r["_field"] == "acc_x" or
            r["_field"] == "acc_y" or
            r["_field"] == "acc_z" or
            r["_field"] == "gyro_x" or
            r["_field"] == "gyro_y" or
            r["_field"] == "gyro_z")
        )
        |> filter(fn: (r) => r["node"] == "{safe_node}")
        |> group(columns: ["node"])
        |> pivot(
            rowKey: ["_time"],
            columnKey: ["_field"],
            valueColumn: "_value"
        )
        |> sort(columns: ["_time"])
        |> limit(n: {limit})
    '''

    try:
        with InfluxDBClient(
            url=INFLUX_URL,
            token=INFLUX_TOKEN,
            org=INFLUX_ORG,
        ) as client:

            tables = client.query_api().query(
                query=flux_query,
                org=INFLUX_ORG,
            )

            data = []

            # 每个时间戳对应一条记录
            for table in tables:
                for record in table.records:

                    data.append({
                        "time": record.get_time().isoformat(),
                        "node": record.values.get("node", node),
                        "acc_x": record.values.get("acc_x"),
                        "acc_y": record.values.get("acc_y"),
                        "acc_z": record.values.get("acc_z"),
                        "gyro_x": record.values.get("gyro_x"),
                        "gyro_y": record.values.get("gyro_y"),
                        "gyro_z": record.values.get("gyro_z"),
                    })

            # 按时间排序
            data.sort(key=lambda item: item["time"])

            return {
                "bucket": INFLUX_BUCKET,
                "measurement": "imu",
                "node": node,
                "minutes": minutes,
                "count": len(data),
                "data": data,
            }

    except Exception as exc:
        print(f"InfluxDB acceleration query failed: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Failed to query acceleration data from InfluxDB",
        )
