import gradio as gr
from functools import partial

from app.ui.states.state_llm import State_LLM
from app.ui.states.state_tts import State_TTS
from app.ui.states.state_lesson import State_Lesson
from app.ui.dialogs.confirm_dialog import ConfirmDialog
from app.ui.components.tab_ai import Tab_AI
from app.ui.components.tab_lesson import Tab_Lesson
from app.ui.dialogs.gen_lesson_dialog import GenLessonDialog
from app.ui.dialogs.lesson_gen_info_dialog import LessonGenInfoDialog
from app.utils.paths import PATH_CSS, PATH_JS, PATH_DATA, PATH_AUDIO, PATH_ICONS

class UIService:

    def __init__(self):
        # main body
        with gr.Blocks(fill_height=True, title="Sentence Forge", ) as self.body:

            # State Manages
            state_llm = State_LLM()
            state_tts = State_TTS()
            state_lesson = State_Lesson()

            # popup dialogs
            confirm_dialog = ConfirmDialog()
            gen_lesson_dialog = GenLessonDialog(state_lesson=state_lesson, state_llm=state_llm)
            lesson_gen_info_dialog = LessonGenInfoDialog(state_lesson=state_lesson)

            # Header
            with gr.Row():
                gr.Image(str(PATH_ICONS/'icon-no-bg.png'), elem_id="main-title-img", min_width=55, height=40, scale=0, container=False, buttons=[], interactive=False)
                gr.Markdown("# Sentence Forge", elem_id="main-title", scale=1)

                with gr.Row(elem_classes=["cur-ai"], scale=0):
                    gr.Textbox(value="LLM", elem_id="cur-ai-title", max_lines=1, scale=0, container=False)
                    self.chosen_llm = gr.Textbox(elem_id="cur-ai-name", max_lines=1, scale=0, container=False)

                with gr.Row(elem_classes=["cur-ai"], scale=0):
                    gr.Textbox(value="TTS", elem_id="cur-ai-title", max_lines=1, scale=0, container=False)
                    self.chosen_tts = gr.Textbox(elem_id="cur-ai-name", max_lines=1, scale=0, container=False)

            # Tabs
            with gr.Row():
                Tab_Lesson(
                    state_lesson, 
                    state_tts, 
                    confirm_dialog, 
                    gen_lesson_dialog, 
                    lesson_gen_info_dialog,
                )
                Tab_AI(
                    state_llm, 
                    state_tts,
                    confirm_dialog
                )

            self.register_events(state_lesson, state_llm, state_tts)

    def register_events(
        self,
        state_lesson: State_Lesson,
        state_llm: State_Lesson,
        state_tts: State_TTS,
    ):

        # On load
        self.body.load(
            partial(self.on_load, state_lesson, state_llm, state_tts),
            outputs=self.on_load_outputs(state_lesson, state_llm, state_tts),
            show_progress="hidden",
        )

        # current LLM
        state_llm.cur_model.change(
            self.on_change_cur_model,
            inputs=[state_llm.cur_model, state_llm.configs],
            outputs=[self.chosen_llm],
            show_progress="hidden",
            queue=False,
        )

        state_llm.configs.change(
            self.on_change_cur_model,
            inputs=[state_llm.cur_model, state_llm.configs],
            outputs=[self.chosen_llm],
            show_progress="hidden",
            queue=False,
        )

        # current TTS
        state_tts.cur_model.change(
            self.on_change_cur_model,
            inputs=[state_tts.cur_model, state_tts.configs],
            outputs=[self.chosen_tts],
            show_progress="hidden",
            queue=False,
        )

        state_tts.configs.change(
            self.on_change_cur_model,
            inputs=[state_tts.cur_model, state_tts.configs],
            outputs=[self.chosen_tts],
            show_progress="hidden",
            queue=False,
        )

    # region events

    def on_load(
        self,
        state_lesson: State_Lesson,
        state_llm: State_Lesson,
        state_tts: State_TTS,
    ):
        outs = (
            *state_lesson.init_load(),
            *state_llm.init_load(),
            *state_tts.init_load(),
        )
        print("Loading Finished")
        return outs

    def on_load_outputs(
        self,
        state_lesson: State_Lesson,
        state_llm: State_Lesson,
        state_tts: State_TTS,
    ):
        return ( 
            *state_lesson.init_load_outputs(),
            *state_llm.init_load_outputs(),
            *state_tts.init_load_outputs(),
        )

    def on_change_cur_model(
        self, 
        cur_model: int, 
        configs: list
    ):
        model_name = "-- Not Selected --"
        if cur_model != -1 and len(configs) > cur_model:
            model_name = configs[cur_model].alias
        return gr.update(value=model_name)

    # endregion events

    # region public interface
    
    def launch(
        self,
        url: str,
        port: int,
        share: bool = True,
        inbrowser: bool = True,
        prevent_thread_lock = False,
    ):
        """
        Start the APP
        """

        # load css
        css_paths = [
            file_path
            for file_path in PATH_CSS.rglob(f"*.css")
        ]

        # load js
        external_js = ""
        with open(PATH_JS, "r", encoding="utf-8") as f:
            external_js = f.read()
            # print(external_js)

        # lauch
        self.body.queue(
            max_size=20,                 
            default_concurrency_limit=35,
        ).launch(
            server_name=url, 
            server_port=port, 
            inbrowser=inbrowser,
            css_paths=css_paths,
            js=external_js,
            share=share,
            prevent_thread_lock=prevent_thread_lock, # Run launch in a background thread without blocking the main thread
            allowed_paths=[
                str(PATH_DATA), 
                str(PATH_AUDIO),
            ],
            favicon_path=PATH_ICONS/'icon-64.ico',
            footer_links=[],
        )

    def close(self):
        self.body.close()

    def get_local_url(self):
        return self.body.local_url

    # endregion public interface
