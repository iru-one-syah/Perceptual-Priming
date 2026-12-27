# Japanese perceptual priming demonstration.
# Requires numpy, scipy and local VOICEVOX.
# Assumes VOICEVOX returns mono 16-bit PCM speech at 44100 Hz.
# Method inspired by Karunathilake et al. (2023):
# https://doi.org/10.1073/pnas.2309166120
# Digital RMS matching is not acoustic SPL calibration.

from pathlib import Path
from io import BytesIO
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import json
import numpy as np
from scipy import signal
from scipy.io import wavfile

# %% Settings
FS = 44100
SPEAKER_ID = 13
VOICEVOX_URL = "http://127.0.0.1:50021"
BAND_EDGES = (70, 432, 1402, 4000)
ENVELOPE_HZ = 30
SEED = 20261127
OUTPUT_DIR = Path(__file__).resolve().parent / "WAVs"

DEMO_TEXT = ('昨日の午後、駅の近くにある小さな本屋に立ち寄りました。'
             '入口のそばには古い地図が並んでいて、奥の棚には世界の料理を紹介する本がありました。'
             'その中から一冊を選んで、帰り道に公園のベンチで少し読みました。')

# %% 1. Generate speech using VOICEVOX
url = VOICEVOX_URL + '/audio_query?' + urlencode({'text': DEMO_TEXT, 'speaker': SPEAKER_ID})
request = Request(url, data=b'', headers={'Content-Type': 'application/json'}, method='POST')
with urlopen(request, timeout=180) as response:
    query = json.loads(response.read())

query['outputSamplingRate'] = FS
query['outputStereo'] = False
query['speedScale'] = 1.0
query['prePhonemeLength'] = 0.15
query['postPhonemeLength'] = 0.15

url = VOICEVOX_URL + '/synthesis?' + urlencode({'speaker': SPEAKER_ID})
payload = json.dumps(query, ensure_ascii=False).encode('utf-8')
request = Request(url, data=payload, headers={'Content-Type': 'application/json'}, method='POST')
with urlopen(request, timeout=180) as response:
    sr, data = wavfile.read(BytesIO(response.read()))

# %% 2. Prepare clear speech
clean = data.astype(np.float64) / 32768
clean = clean - np.mean(clean)
lowpass = signal.ellip(3, 1, 60, BAND_EDGES[-1], fs=FS, output='sos')
clean = signal.sosfiltfilt(lowpass, clean)

# %% 3. Noise vocoding
rng = np.random.default_rng(SEED)
degraded = np.zeros_like(clean)
env_filter = signal.butter(4, ENVELOPE_HZ, fs=FS, output='sos')

for low, high in zip(BAND_EDGES[:-1], BAND_EDGES[1:]):
    # Bandpass-filter the speech.
    band_filter = signal.butter(4, [low, high], btype='bandpass', fs=FS, output='sos')
    speech_band = signal.sosfiltfilt(band_filter, clean)

    # Extract the speech envelope.
    rectified = np.maximum(speech_band, 0)
    envelope = signal.sosfiltfilt(env_filter, rectified)
    envelope = np.maximum(envelope, 0)

    # Generate band-limited Gaussian noise with unit RMS.
    noise = rng.standard_normal(clean.size)
    carrier = signal.sosfiltfilt(band_filter, noise)
    carrier /= np.sqrt(np.mean(np.square(carrier)))

    # Modulate the noise and add the result to the output.
    degraded += envelope * carrier

# %% 4. Apply 20-ms onset and offset ramps
n = int(0.020 * FS)
ramp = 0.5 * (1 - np.cos(np.linspace(0, np.pi, n)))
clean[:n] *= ramp
clean[-n:] *= ramp[::-1]
degraded[:n] *= ramp
degraded[-n:] *= ramp[::-1]

# %% 5. Match RMS and prevent clipping
rms_clear = np.sqrt(np.mean(np.square(clean)))
rms_degraded = np.sqrt(np.mean(np.square(degraded)))
degraded *= rms_clear / rms_degraded

gain = 0.8 / max(np.max(np.abs(clean)), np.max(np.abs(degraded)))
clean *= gain
degraded *= gain

# %% 6. Save WAV files
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
wavfile.write(OUTPUT_DIR / '01_Noise_Vocoded.wav', FS, np.rint(degraded * 32767).astype(np.int16))
wavfile.write(OUTPUT_DIR / '02_Clear_Speech.wav', FS, np.rint(clean * 32767).astype(np.int16))
