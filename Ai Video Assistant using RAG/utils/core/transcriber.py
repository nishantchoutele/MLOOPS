
import os
import tempfile
from pathlib import Path

import whisper
import requests
from pydub import AudioSegment
from dotenv import load_dotenv


# ==========================================================
# CONFIGURATION
# ==========================================================

load_dotenv()

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_STT_TRANSLATE_URL = (
    "https://api.sarvam.ai/speech-to-text-translate"
)
SARVAM_MODEL = os.getenv(
    "SARVAM_STT_MODEL",
    "saaras:v2.5"
)

# Sarvam synchronous API audio segment size
SARVAM_PIECE_SECONDS = 25

# Whisper model instance
_model = None


# ==========================================================
# WHISPER - LOCAL MODEL
# ==========================================================

def load_model():
    """Load the Whisper model once and reuse it."""

    global _model

    if _model is None:

        print(f"\nLoading Whisper model: {WHISPER_MODEL} ...")

        _model = whisper.load_model(
            WHISPER_MODEL
        )

        print("Whisper model loaded successfully.")

    return _model


def transcribe_chunk_whisper(
    chunk_path: str
) -> str:
    """Transcribe audio using local Whisper."""

    model = load_model()

    print(f"\nWhisper processing: {chunk_path}")

    result = model.transcribe(
        chunk_path,
        task="transcribe"
    )

    return result["text"].strip()


# ==========================================================
# SARVAM AI - CLOUD TRANSCRIPTION / TRANSLATION
# ==========================================================

def _send_to_sarvam(
    piece_path: str
) -> str:
    """Send one short WAV piece to Sarvam."""

    if not SARVAM_API_KEY:
        raise RuntimeError(
            "SARVAM_API_KEY is missing from your .env file."
        )

    headers = {
        "api-subscription-key": SARVAM_API_KEY
    }

    with open(piece_path, "rb") as audio_file:

        files = {
            "file": (
                os.path.basename(piece_path),
                audio_file,
                "audio/wav"
            )
        }

        data = {
            "model": SARVAM_MODEL,
            "with_diarization": "false"
        }

        response = requests.post(
            SARVAM_STT_TRANSLATE_URL,
            headers=headers,
            files=files,
            data=data,
            timeout=120
        )

    if not response.ok:

        print(
            f"\nSarvam error: {response.status_code}"
        )

        print(response.text)

        response.raise_for_status()

    result = response.json()

    return result.get(
        "transcript",
        ""
    ).strip()


def transcribe_chunk_sarvam(
    chunk_path: str
) -> str:
    """
    Split audio into 25-second pieces and
    transcribe/translate using Sarvam.
    """

    if not SARVAM_API_KEY:
        raise RuntimeError(
            "SARVAM_API_KEY is not set."
        )

    audio = AudioSegment.from_file(
        chunk_path
    )

    piece_length_ms = (
        SARVAM_PIECE_SECONDS * 1000
    )

    total_pieces = (
        len(audio) + piece_length_ms - 1
    ) // piece_length_ms

    transcripts = []

    print(
        f"\nSarvam transcription started."
        f"\nTotal pieces: {total_pieces}"
    )

    with tempfile.TemporaryDirectory() as temp_dir:

        for i, start in enumerate(
            range(0, len(audio), piece_length_ms)
        ):

            piece = audio[
                start:start + piece_length_ms
            ]

            piece_path = os.path.join(
                temp_dir,
                f"piece_{i + 1}.wav"
            )

            piece.export(
                piece_path,
                format="wav"
            )

            print(
                f"\nSarvam piece "
                f"{i + 1}/{total_pieces}"
            )

            transcript = _send_to_sarvam(
                piece_path
            )

            transcripts.append(
                transcript
            )

    return " ".join(
        transcripts
    ).strip()


# ==========================================================
# TRANSCRIPTION ROUTER
# ==========================================================

def transcribe_chunk(
    chunk_path: str,
    language: str = "english"
) -> str:
    """
    Route audio based on language preference.

    english:
        Local Whisper

    hinglish:
        Sarvam AI translation/transcription
    """

    language = language.lower().strip()

    if language == "hinglish":

        return transcribe_chunk_sarvam(
            chunk_path
        )

    elif language == "english":

        return transcribe_chunk_whisper(
            chunk_path
        )

    else:

        raise ValueError(
            "Unsupported language option. "
            "Use 'english' or 'hinglish'."
        )


# ==========================================================
# TRANSCRIBE ALL AUDIO CHUNKS
# ==========================================================

def transcribe_all(
    chunks: list,
    language: str = "english"
) -> str:
    """Transcribe multiple audio chunks."""

    full_transcript = []

    engine = (
        "Sarvam AI"
        if language.lower() == "hinglish"
        else "Whisper"
    )

    print(
        f"\nUsing {engine} for transcription."
    )

    total_chunks = len(chunks)

    for i, chunk_path in enumerate(chunks):

        print("\n" + "=" * 60)

        print(
            f"Transcribing chunk "
            f"{i + 1}/{total_chunks}"
        )

        print(
            f"File: {chunk_path}"
        )

        print("=" * 60)

        transcript = transcribe_chunk(
            chunk_path,
            language=language
        )

        full_transcript.append(
            transcript
        )

    print(
        "\nTranscription completed."
    )

    return "\n".join(
        full_transcript
    ).strip()


# ==========================================================
# SAVE TRANSCRIPTION
# ==========================================================

def save_transcription(
    transcription: str,
    output_path: str
) -> str:
    """Save transcript to a TXT file."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        transcription,
        encoding="utf-8"
    )

    print(
        f"\nTranscript saved: {output_path}"
    )

    return str(output_path)


# ==========================================================
# MODULE TEST
# ==========================================================

if __name__ == "__main__":

    print(
        "Transcriber module loaded successfully."
    )

    print("\nAvailable engines:")

    print("1. Whisper (Local) - English")

    print("2. Sarvam AI (Cloud) - Hinglish")
