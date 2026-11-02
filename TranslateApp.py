import os
import deepl
import gradio as gr
from dotenv import load_dotenv
from faster_whisper import WhisperModel
from languages import SOURCE_LANG,TARGET_LANG

load_dotenv()
DEEPL_API_KEY = os.environ.get("DEEPL_API_KEY","")

client = deepl.DeepLClient(DEEPL_API_KEY)

model = WhisperModel("base", device="cpu",compute_type="int8")

#Function to convert language codes to readable names for display purposes
def code_to_name(lang_code):
    for name,source_code in SOURCE_LANG.items():
        if source_code == lang_code:
            return name
    return lang_code

#Translation function using DeepL API
def translate_text(text,target_code):
    if client is None:
        raise RuntimeError("DeepL API key is missing")
    try:
        result = client.translate_text(text, target_lang=target_code)
    except deepl.AuthorizationException:
        raise RuntimeError("DeepL rejected the API key")
    except deepl.QuotaExceededException:
        raise RuntimeError("DeepL free quota exceeded")
    return result.text

#Function that transcribe's audio to text and then translates it
def transcribe(audio_path,source_name,target_name):
    if audio_path is None:
        return "No Audio"

    #Gets the source code for chosen language, if no language was chosen, it will default to Auto-detect
    source_code = SOURCE_LANG.get(source_name)
    target_code = TARGET_LANG[target_name]

    #Audio-to-text part
    try:
        segments, info = model.transcribe(audio_path, beam_size=5, language=source_code)
        text = ""
        for segment in segments:
            text = text + segment.text
        text = text.strip()
        if not text:
            return "No audio detected"
    except Exception as e:
        return f"Transcription error: {e}"


    #Translate the text given from the audio
    try:
        translated = translate_text(text,target_code)
    except Exception as e:
        return text,f"Translation error : {e}"

    return text,translated

#User Interface
with gr.Blocks() as app:
    gr.Markdown("## Speech to Text Translation App")

    with gr.Row():
        source_dropdown = gr.Dropdown(
            choices = list(SOURCE_LANG.keys()),
            value="Auto-detect",
            label="Source Language"
        )
        target_dropdown = gr.Dropdown(
                    choices = list(TARGET_LANG.keys()),
                    value="Spanish",
                    label="Target Language"
                )
    output = gr.Textbox(label="You said",lines=4)
    translation = gr.Textbox(label="Translation",lines=4)

    mic = gr.Audio(
            sources=["microphone"],
            type="filepath",
            label="Click button to record and click again to stop",
            waveform_options=gr.WaveformOptions(show_recording_waveform=False)
        )

    mic.stop_recording(
        transcribe,
        inputs=[mic,source_dropdown,target_dropdown],
        outputs=[output,translation]
    )

if __name__ == "__main__":
    app.launch()