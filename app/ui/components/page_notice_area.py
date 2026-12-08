import gradio as gr

from app.managers.event_manager import EventManager
from app.ui.states.state_lesson import State_Lesson, Meta
from app.utils.sheet import Sheet

ERROR_TEMPLATE = "<span style='color: #e39696; font-size: 18px;'>{msg}</span>"
CORRECT_TEMPLATE = "<span style='color: #6ce38a; font-size: 35px;'>{msg}</span>"
PASSED_MSG = CORRECT_TEMPLATE.format(msg="🌟Well done!💯✅")

class PageNoticeArea:

    def __init__(self, 
        em: EventManager,
        state_lesson: State_Lesson,         
    ):
        self.em = em
        self.state_lesson = state_lesson

        with gr.Row(min_height=10, elem_classes=["tip-bar"]):
            with gr.Column(scale=0, min_width=100):
                gr.HTML(f"<div class='tip-bubble tip-incorrect'>incorrect</div>")
            with gr.Column(scale=0, min_width=100):
                gr.HTML(f"<div class='tip-bubble tip-case-issue'>case issue</div>")
            with gr.Column(scale=0, min_width=100):
                gr.HTML(f"<div class='tip-bubble tip-partially'>partially</div>")
            with gr.Column(scale=0, min_width=100):
                gr.HTML(f"<div class='tip-bubble tip-correct'>correct</div>")

        self.message = gr.Markdown(scale=0, elem_id="tip-msg", visible=True)
        self.src_selector = gr.Markdown(scale=0, elem_id="tip-src")

        self.register_rendering_events()

    def register_rendering_events(self):

        self.em.on(["meta-progress_idx", "meta-is_passed", "choose-lesson"],
            fn=self.on_change_progress_idx_or_is_passed,
            outputs=[self.message, self.src_selector],
        )

        self.em.on(["input-error"],
            fn=self.on_change_input_error,
            outputs=[self.message],
        )

    def on_change_progress_idx_or_is_passed(
        self,
        meta: Meta,
        sheet: Sheet,
    ) -> tuple:
        is_passed = self.state_lesson.is_phrase_passed(meta, meta.progress_idx)
        src = sheet[meta.progress_idx, "SRC"] if len(sheet) > meta.progress_idx else ""
        return (
            gr.update(value=self.get_passed_msg() if is_passed else ""),
            gr.update(value=src, visible=is_passed),
        )

    def on_change_input_error(
        self,
        error_message: str,
    ) -> tuple:
        
        if error_message == "":
            formatted = self.get_passed_msg()
        else:
            formatted = self.format_error(msg=error_message)

        return gr.update(value=formatted, visible=True)

    @staticmethod
    def format_error(msg: str) -> str:
        return ERROR_TEMPLATE.format(msg=msg)

    @staticmethod
    def get_passed_msg() -> str:
        return PASSED_MSG