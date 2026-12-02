import gradio as gr

from app.ui.states.state_lesson import State_Lesson, Meta
from app.utils.sheet import Sheet

ERROR_TEMPLATE = "<span style='color: #e39696; font-size: 18px;'>{msg}</span>"
CORRECT_TEMPLATE = "<span style='color: #6ce38a; font-size: 35px;'>{msg}</span>"
PASSED_MSG = CORRECT_TEMPLATE.format(msg="🌟Well done!💯✅")

class PageNoticeArea:

    def __init__(self, 
        state_lesson: State_Lesson,         
    ):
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

        self.message = gr.Markdown(scale=0, elem_id="tip-msg")
        self.src_selector = gr.Markdown(scale=0, elem_id="tip-src")

        self.register_events()

    def register_events(self):
        self.state_lesson.m_is_passed.change(
            self.on_change_is_passed,
            inputs=[self.state_lesson.m_is_passed],
            outputs=[self.message, self.src_selector],
            show_progress="hidden",
            queue=False,
        )

        self.state_lesson.m_page.change(
            self.on_change_page,
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet],
            outputs=[self.src_selector],
            show_progress="hidden",
            queue=False,
        )

    def on_change_is_passed(
        self,
        m_is_passed: bool,
    ) -> dict:

        return (
            gr.update(value=self.get_passed_msg(), visible=m_is_passed),
            gr.update(visible=m_is_passed),
        )

    def on_change_page(
        self,
        cur_meta: Meta,
        cur_sheet: Sheet,
    ) -> dict:

        if not cur_meta:
            return gr.skip()        

        return gr.update(value=cur_sheet[cur_meta.progress_idx, "SRC"])

    @staticmethod
    def format_error(msg: str) -> str:
        return ERROR_TEMPLATE.format(msg=msg)

    @staticmethod
    def get_passed_msg() -> str:
        return PASSED_MSG