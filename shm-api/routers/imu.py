import os
import psycopg2
from psycopg2.extras import RealDictCursor

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api", tags=["IMU Data"])


def get_pg_connection():
    return psycopg2.connect(
        host=os.getenv("PG_HOST", "localhost"),
        port=os.getenv("PG_PORT", "5432"),
        dbname=os.getenv("PG_DATABASE", "shm"),
        user=os.getenv("PG_USER", "postgres"),
        password=os.getenv("PG_PASSWORD")
    )


@router.get("/imu-data")
def get_imu_data(limit: int = Query(default=100, ge=1, le=1000)):
    try:
        conn = get_pg_connection()

        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT
                        date,
                        elapsed_ms,
                        acc_x_g,
                        acc_y_g,
                        acc_z_g,
                        gyro_x_dps,
                        gyro_y_dps,
                        gyro_z_dps
                    FROM public.imu_data
                    ORDER BY date DESC, elapsed_ms DESC
                    LIMIT %s
                """, (limit,))

                rows = cur.fetchall()

                result = []
                for row in rows:
                    item = dict(row)
                    item["date"] = item["date"].isoformat()
                    result.append(item)

                return result

        finally:
            conn.close()

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PostgreSQL query failed: {str(e)}"
        )