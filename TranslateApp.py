import os
import deepl
import gradio as gr
import tempfile
from dotenv import load_dotenv
from faster_whisper import WhisperModel
from gtts import gTTS
from gtts.lang import tts_langs
from languages import SOURCE_LANG,TARGET_LANG
from styles import THEME,CSS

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

def badge(text):
    if not text:
        return ""
    return f'<span class ="badge">{text}</span>'

def source_badge(source_name):
    if source_name == "Auto-detect":
        return badge("")
    return badge(source_name)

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
    target_badge = badge(target_name)
    if audio_path is None:
        return "No Audio","",source_badge(source_name),target_badge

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
            return "No audio detected","",source_badge(source_name),target_badge
    except Exception as e:
        return f"Transcription error: {e}","",source_badge(source_name),target_badge

    if source_code is None:
        heard_badge = badge(f"Detected: {code_to_name(info.language)}")
    else:
        heard_badge = source_badge(source_name)


    #Translate the text given from the audio
    try:
        translated = translate_text(text,target_code)
    except Exception as e:
        return text,f"Translation error : {e}",heard_badge,target_badge

    return text,translated,heard_badge,target_badge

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

#The system may make mistakes, so this function will help them fix those mistakes by typing in the textbox.
def retranslate(heard,target_name,last_heard):
    if not heard or not heard.strip() or heard.strip() == (last_heard or "").strip():
        return gr.update(),last_heard
    try:
        translated = translate_text(heard.strip(),TARGET_LANG[target_name])
    except Exception as e:
        gr.Warning(f"Translation error: {e}")
        return gr.update(),last_heard
    return translated,heard
#Import our CSS and Themes
GRADIO_6 = int(gr.__version__.split(".")[0]) >= 6
blocks_kwargs = {} if GRADIO_6 else {"theme":THEME,"css":CSS}
launch_kwargs = {"theme":THEME,"css":CSS} if GRADIO_6 else {}
#User Interface
with gr.Blocks() as app:
    gr.Markdown("## Voice Translation App\nSpeak, see what was heard, read the translation.", elem_id="app-title")

    with gr.Row(elem_id="lang-row"):
        source_dropdown = gr.Dropdown(
            choices = list(SOURCE_LANG.keys()),
            value="Auto-detect",
            label="Source Language"
        )
        swap_button = gr.Button("⇄", scale = 0, min_width = 90, elem_id="swap-btn")
        target_dropdown = gr.Dropdown(
                    choices = list(TARGET_LANG.keys()),
                    value="Spanish",
                    label="Target Language"
                )
    with gr.Row():
        with gr.Column():
            with gr.Row(elem_classes="heading-row"):
                gr.HTML('<span class="field-label">Heard</span>')
                heard_badge = gr.HTML("",elem_classes="badge-box")
            output = gr.Textbox(show_label=False,lines=9,max_lines=9,elem_classes="text-box", placeholder="What you say appears here. To fix a mistake, edit the text, then " \
            "click outside the box or press Shift+Enter to update the translation.")
        with gr.Column():
            with gr.Row(elem_classes="heading-row"):
                gr.HTML('<span class="field-label">Translation</span>')
                translation_badge = gr.HTML(badge("Spanish"),elem_classes="badge-box")
            translation = gr.Textbox(show_label=False,lines=9,max_lines=9,elem_classes="text-box")

    with gr.Row(elem_id="actions-row"):
        copy_button = gr.Button("Copy",scale=0,min_width=100,elem_id="copy-btn")
        speak_button = gr.Button("",scale=0,min_width=54,elem_id="speak-btn")

    last_heard = gr.State("")
    
    tts_audio = gr.Audio(type="filepath",autoplay=True,interactive=False,visible="hidden",elem_classes="hidden-audio")
    mic = gr.Audio(
            sources=["microphone"],
            type="filepath",
            show_label=False,
            elem_id="mic",
            waveform_options=gr.WaveformOptions(show_recording_waveform=False)
        )
    mic.stop_recording(
        transcribe,
        inputs=[mic,source_dropdown,target_dropdown],
        outputs=[output,translation,heard_badge,translation_badge]
    ).then(
        lambda text: text,
        inputs=output,
        outputs=last_heard
    )

    mic.clear(
        lambda: ("","","",badge(""),None),
        inputs=None,
        outputs=[output,translation,heard_badge,translation_badge,tts_audio]
    )
    source_dropdown.change(source_badge,inputs=source_dropdown,outputs=heard_badge)
    target_dropdown.change(badge,inputs=target_dropdown,outputs=translation_badge)
    swap_button.click(
        swap_languages,
        inputs =[source_dropdown,target_dropdown,output,translation],
        outputs =[source_dropdown,target_dropdown,output,translation]
    ).then(
        lambda text: text,
        inputs=output,
        outputs=last_heard
    )

    for event in (output.blur,output.submit):
        event(
            retranslate,
            inputs=[output,target_dropdown,last_heard],
            outputs=[translation,last_heard]
        )
    copy_button.click(
        None,
        inputs=translation,
        outputs=None,
        js="""(text) => {
            const btn = document.querySelector('#copy-btn');
            const flash = (label, cls) => {
                if (!btn) return;
                btn.textContent = label;
                btn.classList.add(cls);
                setTimeout(() => { btn.textContent = 'Copy'; btn.classList.remove(cls); }, 1500);
            };
            if (!text) { flash('Nothing yet', 'warn'); return; }
            navigator.clipboard.writeText(text)
                .then(() => flash('Copied!', 'copied'))
                .catch(() => flash('Copy failed', 'warn'));
        }"""
    )
    speak_button.click(
        speak,
        inputs=[translation,target_dropdown],
        outputs=tts_audio
    )

if __name__ == "__main__":
    app.launch(**launch_kwargs)