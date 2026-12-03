import gradio as gr

from app.utils.sheet import Sheet
from app.ui.dialogs.confirm_dialog import ConfirmDialog
from app.ui.dialogs.lesson_gen_info_dialog import LessonGenInfoDialog
from app.ui.states.state_lesson import State_Lesson
from app.ui.states.state_tts import State_TTS
from app.ui.models.meta import Meta
from app.ui.components.progress_bar_lesson import ProgressBarLesson
from app.ui.components.lesson_title_bar import LessonTitleBar
from app.ui.components.page_notice_area import PageNoticeArea
from app.ui.components.page_input_area import PageInputArea
from app.ui.components.page_control_area import PageControlArea

class Tab_Lesson_Chosen:
    def __init__(
            self, 
            state_lesson: State_Lesson, 
            state_tts: State_TTS, 
            confirm_dialog: ConfirmDialog, 
            lesson_gen_info_dialog: LessonGenInfoDialog,
        ):

        self.state_lesson = state_lesson

        ProgressBarLesson(state_lesson)
        LessonTitleBar(state_lesson, confirm_dialog)

        # empty content
        with gr.Column(visible=False, scale=0) as self.empty_content:
            with gr.Column(elem_classes=["empty-lesson-wrapper"]):
                gr.Markdown(f"-- There's nothing here yet. --", elem_classes=["empty-lesson"], scale=0, min_width=10)

        # lesson content
        with gr.Column(visible=False, scale=0) as self.lesson_content:

            self.display_lang_1 = gr.Markdown(elem_classes=["phrase"], scale=0, min_width=10)
            self.display_lang_2 = gr.Markdown(elem_classes=["phrase"], scale=0, min_width=10)

            input_area = PageInputArea(state_lesson)
            notice_area = PageNoticeArea(state_lesson)
            control_area = PageControlArea(
                state_lesson=state_lesson, 
                state_tts=state_tts, 
                confirm_dialog=confirm_dialog,
                lesson_gen_info_dialog=lesson_gen_info_dialog, 
                notice_area=notice_area,
            )
            input_area.set_controler(control_area)
            
        self.register_rendering_events(state_lesson)

    def register_rendering_events(
        self, 
        state_lesson: State_Lesson
    ):

        fn, outputs = state_lesson.add_choose_lesson_event(
            fn=self.on_change_sheet,
            outputs=[self.empty_content, self.lesson_content],
        )
        state_lesson.cur_sheet.change(
            fn,
            inputs=[state_lesson.cur_meta, state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )

        fn, outputs = state_lesson.add_choose_lesson_event(
            fn=self.on_change_page,
            outputs=[self.display_lang_1, self.display_lang_2],
        )
        state_lesson.m_page.change(
            fn,
            inputs=[state_lesson.cur_meta, state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )

    def on_change_sheet(
        self,
        meta: Meta,
        sheet: Sheet,
    ):
        has_content = sheet != None and len(sheet) > 0
        return (
            gr.update(visible=not has_content),
            gr.update(visible=has_content),
        )

    def on_change_page(
        self,
        meta: Meta,
        sheet: Sheet,
    ) -> tuple:
        if not meta:
            return gr.skip()
        
        progress_idx = meta.progress_idx

        display_1 = sheet[progress_idx, "DIS_1"]
        if not isinstance(display_1, str):
            display_1 = ""

        display_2 = sheet[progress_idx, "DIS_2"]
        if not isinstance(display_2, str):
            display_2 = ""

        return (
            gr.update(value=display_1, visible=display_1 != ""),
            gr.update(value=display_2, visible=display_2 != ""),
        )

