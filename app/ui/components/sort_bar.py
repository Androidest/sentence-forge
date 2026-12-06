import gradio as gr

from app.managers.event_manager import EventManager
from app.ui.states.state_lesson import (
    State_Lesson, 
    SORTING_OPTIONS, 
)

class SortBar:

    def __init__(
        self, 
        em: EventManager,
        state_lesson: State_Lesson,
    ):
        self.state_lesson = state_lesson
        
        with gr.Column(scale=0): # using column to limit the width
            with gr.Row(scale=0, elem_classes=["sort-buttons-bar"]):

                btns = []
                types = SORTING_OPTIONS.__args__
                for i, option in enumerate(types):

                    style_pos = 'sort-btn-mid'
                    if i == 0:
                        style_pos = 'sort-btn-left'
                    elif i == len(types) - 1:
                        style_pos = 'sort-btn-right'
                
                    btn = gr.Button(value=option, scale=0, elem_classes=["sort-btn", style_pos], min_width=80) 
                    btns.append(btn)

                for btn in btns:
                    btn.click(
                        self.on_click_sort_by, 
                        inputs=[btn], 
                        outputs=[state_lesson.sort_by]
                    )

                state_lesson.sort_by.change(
                    self.on_change_sort_by,
                    inputs=[state_lesson.sort_by, *btns], 
                    outputs=[*btns],
                )

    def on_change_sort_by(
            self, 
            sort_by: str,
            *btns: str,
        ):
        return tuple(
            gr.update(elem_id="sort-btn-active" if btn == sort_by else "")
            for btn in btns
        )
    
    def on_click_sort_by(
        self, 
        btn_val: str,
    ):
        self.state_lesson.save_cache(
            cur_sort_by = btn_val,
        )
        return btn_val