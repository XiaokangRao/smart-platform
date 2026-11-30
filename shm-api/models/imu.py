from pydantic import BaseModel
from datetime import date

class IMUData(BaseModel):
    date: date
    elapsed_ms: int

    acc_x_g: float
    acc_y_g: float
    acc_z_g: float

    gyro_x_dps: float
    gyro_y_dps: float
    gyro_z_dps: float