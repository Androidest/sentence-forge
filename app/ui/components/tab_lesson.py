import gradio as gr

from app.managers.event_manager import EventManager
from app.ui.dialogs.confirm_dialog import ConfirmDialog
from app.ui.models.meta import Meta
from app.utils.sheet import Sheet
from app.ui.states.state_tts import State_TTS
from app.ui.states.state_lesson import State_Lesson
from app.ui.components.tab_lesson_list import Tab_Lesson_List
from app.ui.components.tab_lesson_chosen import Tab_Lesson_Chosen
from app.ui.dialogs.gen_lesson_dialog import GenLessonDialog
from app.ui.dialogs.lesson_gen_info_dialog import LessonGenInfoDialog

class Tab_Lesson:

    def __init__(
        self, 
        em: EventManager,
        state_lesson: State_Lesson, 
        state_tts: State_TTS, 
        confirm_dialog: ConfirmDialog, 
        gen_lesson_dialog: GenLessonDialog,
        lesson_gen_info_dialog: LessonGenInfoDialog,
    ):
        self.em = em
        self.state_lesson = state_lesson
        
        # only one is displayed at a time
        with gr.Tab("Lessons"):

            # display the list of lessons
            with gr.Column(scale=0, visible=False) as self.lesson_list:
                Tab_Lesson_List(
                    em,
                    state_lesson, 
                    gen_lesson_dialog
                )

            # display the selected lesson
            with gr.Column(scale=0, visible=False) as self.lesson_chosen:
                Tab_Lesson_Chosen(
                    em, 
                    state_lesson, 
                    state_tts, 
                    confirm_dialog, 
                    lesson_gen_info_dialog,
                )

        self.register_rendering_events()

    def register_rendering_events(self):

        self.em.on(["choose-lesson"],
            fn=self.on_choose_lesson,
            outputs=[self.lesson_list, self.lesson_chosen],
        )
        
        self.em.on(["exit-lesson"],
            fn=self.on_exit_lesson,
            outputs=[self.lesson_list, self.lesson_chosen],
        )

    def on_choose_lesson(
        self,
        meta: Meta,
        sheet: Sheet,
    ) -> tuple:
        return (
            gr.update(visible=False),
            gr.update(visible=True),
        )

    def on_exit_lesson(
        self,
    ) -> tuple:
        return (
            gr.update(visible=True),
            gr.update(visible=False),
        )