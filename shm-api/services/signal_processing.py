import numpy as np
from scipy.fft import rfft, rfftfreq

def calculate_fft(acceleration, sampling_rate):
    acceleration = np.asarray(acceleration)

    n = len(acceleration)

    fft_values = rfft(acceleration)
    frequencies = rfftfreq(n, d=1 / sampling_rate)

    amplitude = np.abs(fft_values) / n * 2

    return frequencies, amplitude