import gradio as gr

#---------- Look and feel ----------
THEME = gr.themes.Base(
    primary_hue="orange",
    neutral_hue="stone",
    radius_size=gr.themes.sizes.radius_lg,
    font=[gr.themes.GoogleFont("Lato"),"ui-sans-serif","sans-serif"],
).set(
    body_background_fill="#f7f6f2",
    body_background_fill_dark="#f7f6f2",
    block_background_fill="transparent",
    block_background_fill_dark="transparent",
    block_border_width="0px",
    block_shadow="none",
    input_background_fill="#ffffff",
    input_background_fill_dark="#ffffff",
    input_border_color="#dcdad4",
    input_border_color_dark="#dcdad4",
    input_border_width="1.5px",
    input_shadow="none",
    input_shadow_focus="none",
    body_text_color="#2b2b2b",
    body_text_color_dark="#2b2b2b",
    button_secondary_background_fill="#ffffff",
    button_secondary_background_fill_dark="#ffffff",
    button_secondary_background_fill_hover="#f1f0ec",
    button_secondary_background_fill_hover_dark="#f1f0ec",
    button_secondary_border_color="#dcdad4",
    button_secondary_border_color_dark="#dcdad4",
    button_secondary_text_color="#2b2b2b",
    button_secondary_text_color_dark="#2b2b2b",
)

CSS = """
.gradio-container {width: 100% !important; max-width: 1100px !important; margin: 0 auto !important; padding-top: 16px !important;}
.gradio-container .main {width: 100% !important; max-width: 1100px !important;}
.form {background: transparent !important; border: none !important; box-shadow: none !important;}
[data-testid="block-info"] {color: #3a3a3a !important; font-weight: 700 !important; font-size: 16px !important;}
#lang-row input {font-size: 18px !important; height: 52px !important;}
div.options {background: #ffffff !important; border: 1.5px solid #dcdad4 !important; border-radius: 12px !important; box-shadow: 0 8px 24px rgba(0,0,0,0.12) !important;}
div.options li.item, div.options li.item span {color: #2b2b2b !important;}
div.options li.item:hover, div.options li.item.active {background: #f1f0ec !important;}
div.options li.item.selected {background: #f7f6f2 !important; font-weight: 700;}
#lang-row .wrap {background: #ffffff !important; border: 1.5px solid #dcdad4 !important;}
#lang-row input {color: #2b2b2b !important;}
#app-title h1 {font-size: 40px; font-weight: 800; margin: 0 0 2px 0; color: #2b2b2b;}
#app-title p {margin: 0 0 8px 4px; color: #777; font-size: 17px;}
.field-label {font-weight: 700; font-size: 16px; color: #3a3a3a;}
.badge {display: inline-block; background: #ebeae6; color: #777; border-radius: 999px; padding: 4px 14px; font-size: 14px; font-weight: 600;}
.heading-row {align-items: center !important; flex-wrap: nowrap !important; gap: 8px !important; margin-bottom: -10px !important;}
.heading-row > div {min-width: 0 !important;}
.badge-box {display: flex; justify-content: flex-end; min-height: 28px;}
#swap-btn {min-width: 64px !important; height: 74px; font-size: 22px; align-self: flex-end; margin-bottom: 10px;}
#lang-row {align-items: flex-end !important;}
.text-box textarea {font-size: 18px !important; line-height: 1.5 !important; padding: 18px 20px !important;}
#actions-row {justify-content: flex-end !important; gap: 12px !important;}
#copy-btn {min-width: 128px !important; height: 54px; white-space: nowrap;}
#copy-btn.copied {background: #e6f4ea !important; border-color: #34a853 !important; color: #1e7e34 !important;}
#copy-btn.warn {background: #fff4e5 !important; border-color: #f0a030 !important; color: #8a5a00 !important;}
#speak-btn {min-width: 54px !important; width: 54px; height: 54px; padding: 0 !important;
    background-repeat: no-repeat; background-position: center; background-size: 28px;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%232b2b2b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><polygon points='11 5 6 9 2 9 2 15 6 15 11 19 11 5'/><path d='M15.5 8.5a5 5 0 0 1 0 7'/><path d='M19 5a10 10 0 0 1 0 14'/></svg>");}
#mic {border: 1.5px solid #dcdad4 !important; border-radius: 14px !important; background: #ffffff !important;}
#mic button[aria-label="Clear"] {width: 40px !important; height: 40px !important; padding: 6px !important; border-radius: 50% !important;
    color: #d93025 !important; background: #ffffff !important; border: 2px solid #d93025 !important;}
#mic button[aria-label="Clear"]:hover {background: #d93025 !important; color: #ffffff !important;}
#mic button[aria-label="Clear"] svg {width: 100% !important; height: 100% !important; stroke-width: 3 !important; transform: scale(1.7);}
#mic div:has(> button[aria-label="Clear"]) {background: transparent !important; border: none !important; box-shadow: none !important;
    top: 50% !important; right: 12px !important; transform: translateY(-50%) !important;}
#mic .mic-select {margin-right: 62px !important;}
#mic button[aria-label="Download"], #mic button[aria-label="Share"] {display: none !important;}
.toast-wrap {top: 50% !important; left: 50% !important; right: auto !important; bottom: auto !important; transform: translate(-50%, -50%) !important;
    width: min(460px, calc(100vw - 32px)) !important; max-width: none !important; z-index: 10000 !important;}
.toast-wrap .toast-item, .toast-wrap .toast-body {width: 100% !important; max-width: none !important;}
.toast-body {background: #ffffff !important; border: 1.5px solid #dcdad4 !important; box-shadow: 0 6px 20px rgba(0,0,0,0.12) !important;}
.toast-body, .toast-body * {color: #2b2b2b !important;}
.toast-body.warning, .toast-body.error {border-color: #d93025 !important;}
.toast-body.warning, .toast-body.warning *, .toast-body.error, .toast-body.error * {color: #d93025 !important;}
.hidden-audio {position: absolute !important; left: -9999px !important; width: 1px !important; height: 1px !important; overflow: hidden !important;}
footer {display: none !important;}
"""