import gradio as gr

from app.ui.states.state_lesson import State_Lesson, Meta
from app.utils.sheet import Sheet

HTML_TEMPLATE = '''
<div class="progress-bar-fill" style="width: ${value.correct_percent}% !important;"></div>
<div class="progress-bar-fill-2" style="width: ${value.page_percent}% !important;"></div>
'''

class ProgressBarLesson:

    def __init__(self, 
        state_lesson: State_Lesson,         
    ):
        self.page_percent = 0
        self.correct_percent = 0

        with gr.Row(elem_classes=["progress-bar-track"]):
            self.bar_fill = gr.HTML(
                value={ 
                    "correct_percent": self.page_percent, 
                    "page_percent": self.correct_percent,
                },
                html_template=HTML_TEMPLATE,
            )

        self.register_rendering_events(state_lesson)

    def register_rendering_events(
        self, 
        state_lesson: State_Lesson
    ):
        fn, outputs = state_lesson.add_choose_lesson_event(
            fn=self.on_change_page,
            outputs=[self.bar_fill],
        )
        state_lesson.m_page.change(
            fn,
            inputs=[state_lesson.cur_meta, state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )

        fn, outputs = state_lesson.add_choose_lesson_event(
            fn=self.on_change_correct_count,
            outputs=[self.bar_fill],
        )
        state_lesson.m_correct_count.change(
            fn,
            inputs=[state_lesson.cur_meta, state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )

    def on_change_page(
        self,
        meta: Meta,
        sheet: Sheet,
    ) -> dict:

        if not meta:
            return gr.skip()

        # update page_percent only
        total = meta.total if meta.total > 0 else -1
        self.page_percent = max((meta.progress_idx + 1) / total * 100, 0)
        return { 
            "correct_percent": self.correct_percent, 
            "page_percent": self.page_percent,
        }

    def on_change_correct_count(
        self,
        meta: Meta,
        sheet: Sheet,
    ) -> dict:

        # update correct_percent only
        total = meta.total if meta.total > 0 else -1
        self.correct_percent = max(meta.correct_count / total * 100, 0)
        return { 
            "correct_percent": self.correct_percent, 
            "page_percent": self.page_percent,
        }
    