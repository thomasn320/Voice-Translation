import os
import deepl
import gradio as gr
import tempfile
from dotenv import load_dotenv
from faster_whisper import WhisperModel
from gtts import gTTS
from gtts.lang import tts_langs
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

def base_code(code):
    return code.split("-")[0].lower()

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
        return "No Audio",""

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
            return "No audio detected",""
    except Exception as e:
        return f"Transcription error: {e}"


    #Translate the text given from the audio
    try:
        translated = translate_text(text,target_code)
    except Exception as e:
        return text,f"Translation error : {e}"

    return text,translated

def swap_languages(source_name,target_name,heard,translated):
    if source_name == "Auto-detect":
        gr.Info("Pick a specific source language (Not Auto-Detect) before swapping")
        return source_name,target_name,heard,translated
    if source_name not in TARGET_LANG or target_name not in SOURCE_LANG:
        gr.Warning("That language pair can't be swapped (one side isn't available in the other list).")
        return source_name,target_name,heard,translated
    return target_name,source_name,translated,heard
#Converts some DeepL codes to Gtts code so there are no errors
GTTS_FROM_DEEPL = {
    "zh":"zh-CN",
    "zh-hans":"zh-CN",
    "zh-hant":"zh-TW",
    "pt-br":"pt",
    "pt-pt":"pt-PT",
}
def to_gtts_code(deepl_code):
    supported = {k.lower():k for k in tts_langs().keys()}
    code = GTTS_FROM_DEEPL.get(deepl_code.lower(),deepl_code.lower())
    if code.lower() in supported:
        return supported[code.lower()]
    return supported.get(base_code(code))

def speak(translated,target_name):
    if not translated or not translated.strip() or translated.startswith("Translation error"):
        gr.Info("Nothing to speak yet - record something first")
        return None
    lang = to_gtts_code(TARGET_LANG[target_name])
    if lang is None:
        gr.Warning(f"Text-to-speech isn't available for {target_name}.")
        return None
    try:
        tts = gTTS(text=translated,lang=lang)
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3",delete = False)
        tmp.close()
        tts.save(tmp.name)
        return tmp.name
    except Exception as e:
        gr.Warning(f"Text-to-speech error: {e}")
        return None
#User Interface
with gr.Blocks() as app:
    gr.Markdown("## Speech to Text Translation App")

    with gr.Row():
        source_dropdown = gr.Dropdown(
            choices = list(SOURCE_LANG.keys()),
            value="Auto-detect",
            label="Source Language"
        )
        swap_button = gr.Button("⇄", scale = 0, min_width = 90)
        target_dropdown = gr.Dropdown(
                    choices = list(TARGET_LANG.keys()),
                    value="Spanish",
                    label="Target Language"
                )
    output = gr.Textbox(label="You said",lines=4)
    translation = gr.Textbox(label="Translation",lines=4)
    with gr.Row():
        speak_button = gr.Button("🔊")

    mic = gr.Audio(
            sources=["microphone"],
            type="filepath",
            label="Click button to record and click again to stop",
            waveform_options=gr.WaveformOptions(show_recording_waveform=False)
        )
    tts_audio = gr.Audio(label="Translation audio",type="filepath",autoplay=True,interactive=False,visible="hidden")
    mic.stop_recording(
        transcribe,
        inputs=[mic,source_dropdown,target_dropdown],
        outputs=[output,translation]
    )

    mic.clear(
        lambda: ("",""),
        inputs=None,
        outputs=[output,translation]
    )
    swap_button.click(
        swap_languages,
        inputs =[source_dropdown,target_dropdown,output,translation],
        outputs =[source_dropdown,target_dropdown,output,translation]
    )
    speak_button.click(
        speak,
        inputs=[translation,target_dropdown],
        outputs=tts_audio
    )

if __name__ == "__main__":
    app.launch()