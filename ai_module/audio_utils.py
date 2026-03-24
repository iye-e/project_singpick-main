import os
import librosa
import soundfile as sf

def ensure_wav(input_path):
    """
    음성 파일을 wav로 변환하고 wav 경로 반환
    """
    if input_path.lower().endswith(".wav"):
        return input_path

    y, sr = librosa.load(input_path, sr=None)
    wav_path = os.path.splitext(input_path)[0] + ".wav"
    sf.write(wav_path, y, sr)
    return wav_path