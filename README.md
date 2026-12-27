# Perceptual Priming Demo

This repository provides a listening demonstration and a simple Python script for generating Japanese noise-vocoded speech. The noise-vocoding procedure was used in our study investigating the effect of perceptual priming on speech-like distortion product otoacoustic emissions (DPOAEs).

> Irwansyah, Otsuka, S., & Nakagawa, S. *Perceptual priming and contralateral suppression of speech-like distortion product otoacoustic emissions*. Manuscript in preparation.

## Listening demo

Listen in the following order at a comfortable volume:

1. Noise-vocoded speech
2. Clear speech
3. The same noise-vocoded speech again

Does the degraded speech sound clearer after hearing its clear version?

For the local demo, download the repository and open `index.html` in your browser. The first and third presentations use the same recording. If the WAV files are not present, generate them using the Python script below.

[Try the online listening demo](https://iru-one-syah.github.io/Perceptual-Priming/index.html)

## Files

```text
Perceptual_Priming_Demo.py
index.html
WAVs/
    01_Noise_Vocoded.wav
    02_Clear_Speech.wav
```

The Python script generates the speech and saves both WAV files. The HTML page provides the listening demonstration using these files.

## Run the Python code

1. Install and open [VOICEVOX](https://voicevox.hiroshiba.jp/).
2. Install the required Python packages:

   ```bash
   pip install numpy scipy
   ```

3. Run [Perceptual_Priming_Demo.py](Perceptual_Priming_Demo.py) in Thonny or Python.

## Noise-vocoding parameters

- Sampling frequency: 44.1 kHz
- Frequency bands: 70–432, 432–1402, and 1402–4000 Hz
- Envelope low-pass cutoff: 30 Hz
- Noise carrier: band-limited Gaussian noise

The clear and noise-vocoded speech signals are digitally RMS-matched. Acoustic SPL calibration is not included in this demonstration.

## References and credits

- Noise-vocoding approach: [Karunathilake et al. (2023)](https://doi.org/10.1073/pnas.2309166120).
- Speech synthesis: [VOICEVOX:青山龍星](https://voicevox.hiroshiba.jp/product/aoyama_ryusei/).

## License

The code is distributed under the MIT license (see [LICENSE](LICENSE)). Generated speech is subject to the applicable VOICEVOX and voice-library terms.
