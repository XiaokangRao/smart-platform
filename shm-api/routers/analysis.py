from fastapi import APIRouter
from services.signal_processing import calculate_fft

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])

@router.post("/fft")
def calculate_imu_fft():

    # 示例数据
    acceleration = [0.01, 0.02, 0.03, 0.01, 0.00]

    sampling_rate = 50

    frequencies, amplitude = calculate_fft(
        acceleration,
        sampling_rate
    )

    return {
        "frequencies": frequencies.tolist(),
        "amplitude": amplitude.tolist()
    }