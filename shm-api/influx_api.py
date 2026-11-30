import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from influxdb_client import InfluxDBClient

# 读取 .env 配置
load_dotenv()

INFLUX_URL = os.getenv("INFLUX_URL")
INFLUX_TOKEN = os.getenv("INFLUX_TOKEN")
INFLUX_ORG = os.getenv("INFLUX_ORG", "lu")
INFLUX_BUCKET = os.getenv("INFLUX_BUCKET", "shm")

# 创建 FastAPI 应用，必须在 @app.get 之前
app = FastAPI(title="SHM Monitoring API")

# 配置跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/acceleration")
def get_acceleration(
    minutes: int = Query(default=1440, ge=1, le=1440),
    node: str = Query(default="1"),
    limit: int = Query(default=2000, ge=1, le=10000),
):
    query = f'''
    from(bucket: "{INFLUX_BUCKET}")
      |> range(start: -{minutes}m)
      |> limit(n: {limit})
    '''

    try:
        with InfluxDBClient(
            url=INFLUX_URL,
            token=INFLUX_TOKEN,
            org=INFLUX_ORG,
        ) as client:

            tables = client.query_api().query(
                query=query,
                org=INFLUX_ORG,
            )

            data = []

            for table in tables:
                for record in table.records:
                    data.append({
                        "time": record.get_time().isoformat(),
                        "measurement": record.get_measurement(),
                        "field": record.get_field(),
                        "value": record.get_value(),
                        "node": record.values.get("node"),
                    })

            return {
                "bucket": INFLUX_BUCKET,
                "count": len(data),
                "data": data,
            }

    except Exception as e:
        print(f"InfluxDB query failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to query InfluxDB",
        )