import gradio as gr

from app.ui.dialogs.confirm_dialog import ConfirmDialog
from app.ui.models.meta import Meta
from app.ui.states.state_tts import State_TTS
from app.ui.states.state_lesson import State_Lesson
from app.ui.components.tab_lesson_list import Tab_Lesson_List
from app.ui.components.tab_lesson_chosen import Tab_Lesson_Chosen
from app.ui.dialogs.gen_lesson_dialog import GenLessonDialog
from app.ui.dialogs.lesson_gen_info_dialog import LessonGenInfoDialog

class Tab_Lesson:

    def __init__(
        self, 
        state_lesson: State_Lesson, 
        state_tts: State_TTS, 
        confirm_dialog: ConfirmDialog, 
        gen_lesson_dialog: GenLessonDialog,
        lesson_gen_info_dialog: LessonGenInfoDialog,
    ):

        # only one is displayed at a time
        with gr.Tab("Lessons"):

            # display the list of lessons
            with gr.Column(scale=0, visible=False) as lesson_list:
                Tab_Lesson_List(
                    state_lesson, 
                    gen_lesson_dialog
                )

            # display the selected lesson
            with gr.Column(scale=0, visible=False) as lesson_chosen:
                Tab_Lesson_Chosen(
                    state_lesson, 
                    state_tts, 
                    confirm_dialog, 
                    lesson_gen_info_dialog,
                )

            # switch event
            state_lesson.cur_meta.change(
                self.on_change_cur_meta,
                inputs=[state_lesson.cur_meta],
                outputs=[lesson_list, lesson_chosen],
                show_progress="hidden",
                queue=False,
            )

    def on_change_cur_meta(
        self,
        cur_meta: Meta,
    ) -> tuple:
        """
        Switch between the `Chosen` and the `List`
        """
        is_chosen = cur_meta != None
        return (
            gr.update(visible=not is_chosen),
            gr.update(visible=is_chosen),
        )