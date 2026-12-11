
import yt_dlp
from pydub import AudioSegment
import os

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def download_audio_from_youtube(url: str) -> str:
    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_path,
        "ffmpeg_location": r"C:\Users\sahil\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin",
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
        "quiet": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = os.path.splitext(ydl.prepare_filename(info))[0] + ".wav"
        print(f"Audio downloaded successfully: {filename}")
        return filename


def convert_to_wav(input_path: str) -> str:
    """Normalize audio to mono, 16kHz WAV."""

    output_path = os.path.splitext(input_path)[0] + "_converted.wav"

    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000)

    audio.export(output_path, format="wav")

    print(f"Converted {input_path} to {output_path}")
    return output_path


def chunk_audio(wav_path : str, chunk_minutes : int = 10) -> list:
    """Chunk audio into smaller segments of specified duration in minutes."""
    audio = AudioSegment.from_wav(wav_path)
    chunk_length_ms = chunk_minutes * 60 * 1000  # Convert minutes to milliseconds
    chunks = []

    for i in range(0, len(audio), chunk_length_ms):
        chunk = audio[i:i + chunk_length_ms]
        chunk_filename = f"{os.path.splitext(wav_path)[0]}_chunk_{i // chunk_length_ms}.wav"
        chunk.export(chunk_filename, format="wav")
        chunks.append(chunk_filename)
        print(f"Created chunk: {chunk_filename}")

    return chunks
    print(chunk_audio(data_final, chunk_minutes=10))



if __name__ == "__main__":
    audio_file = download_audio_from_youtube(
        "https://www.youtube.com/watch?v=PBKMNd1apbk"
    )

    print("Original file:", audio_file)

    converted_audio = convert_to_wav(audio_file)

    print("Normalized file:", converted_audio)

    data_final = chunk_audio(converted_audio, chunk_minutes=10)
    
    print("Final audio chunks:", data_final)

    print("Audio processing completed.")
   