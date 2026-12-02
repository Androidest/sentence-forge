import gradio as gr

from app.ui.states.state_lesson import State_Lesson, Meta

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
            bar_fill = gr.HTML(
                value={ 
                    "correct_percent": self.page_percent, 
                    "page_percent": self.correct_percent,
                },
                html_template=HTML_TEMPLATE,
            )

        state_lesson.m_page.change(
            self.on_change_page,
            inputs=[state_lesson.cur_meta],
            outputs=[bar_fill],
            show_progress="hidden",
            queue=False,
        )

        state_lesson.m_correct_count.change(
            self.on_change_correct_count,
            inputs=[state_lesson.cur_meta],
            outputs=[bar_fill],
            show_progress="hidden",
            queue=False,
        )

    def on_change_page(
        self,
        cur_meta: Meta,
    ) -> dict:

        if not cur_meta:
            return gr.skip()

        # update page_percent only
        total = cur_meta.total if cur_meta.total > 0 else -1
        self.page_percent = max((cur_meta.progress_idx + 1) / total * 100, 0)
        return { 
            "correct_percent": self.correct_percent, 
            "page_percent": self.page_percent,
        }

    def on_change_correct_count(
        self,
        cur_meta: Meta,
    ) -> dict:

        # update correct_percent only
        total = cur_meta.total if cur_meta.total > 0 else -1
        self.correct_percent = max(cur_meta.correct_count / total * 100, 0)
        return { 
            "correct_percent": self.correct_percent, 
            "page_percent": self.page_percent,
        }
    