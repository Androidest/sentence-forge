import gradio as gr

from app.managers.event_manager import EventManager
from app.ui.states.state_lesson import State_Lesson, Meta
from app.utils.sheet import Sheet
from app.ui.components.page_control_area import PageControlArea

class PageInputArea:

    def __init__(self, 
        em: EventManager,
        state_lesson: State_Lesson,         
    ):
        self.controller = None

        @gr.render(show_progress="hidden", queue=False, trigger_mode="once",
            triggers=[state_lesson.m_progress_idx.change, state_lesson.cur_sheet.change], 
            inputs=[state_lesson.cur_meta, state_lesson.cur_sheet],
        )
        def render_lesson_content(meta: Meta, sheet: Sheet):
            if not sheet:
                return
            
            words: list[str] = []
            all: list[str] = []
            input_boxes: list[gr.Textbox] = []
            src = sheet[meta.progress_idx, "SRC"]
            is_passed = state_lesson.is_phrase_passed(meta, meta.progress_idx)

            with gr.Column(elem_classes=["lesson-content"], key="lesson-content"):
                with gr.Row(elem_classes=["phrase-src"], key="phrase-src"):

                    idx = 0
                    for word in src.split(' '):

                        # get the current word and punctuation(if exists)
                        word = word.strip()
                        punctuation = ""
                        if not word[-1].isalpha() and word[-1] != "'":
                            punctuation = word[-1]
                            word = word[:-1]

                        # input to be fill-in
                        idx += 1
                        id = f"tb{idx}_submit"
                        input = gr.Textbox(
                            word if is_passed else "", 
                            key=id,
                            max_lines=1, 
                            scale=0, 
                            min_width=10, 
                            container=False, 
                            elem_classes=["word", "text-input"], 
                            elem_id=id,
                            interactive=True, 
                            max_length=len(word),
                        )

                        # puctuation is a display-only text 
                        if punctuation != "":
                            idx += 1
                            gr.Textbox(
                                punctuation, 
                                key=idx,
                                max_lines=1, 
                                scale=0, 
                                min_width=10, 
                                container=False, 
                                elem_classes=["word", "word-punct"], 
                                interactive=False,
                            )

                        input_boxes.append(input)
                        words.append(word)
                        all.append(word)
                        if punctuation != "":
                            all.append(punctuation)

                    self.controller.register_dynamic_events(
                        words=words,
                        input_boxes=input_boxes,
                    )

                    # A JS script runs on the frontend to control the textboxes color and the input hints feature
                    gr.HTML("", elem_classes=["script"], js_on_load=f'window.updateTextboxes({all})')
            
    def set_controler(
        self, 
        controller: PageControlArea,
    ):
        self.controller = controller
        

    

    