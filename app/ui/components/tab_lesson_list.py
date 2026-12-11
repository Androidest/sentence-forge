import gradio as gr
from functools import partial # closure variable capture

from app.managers.event_manager import EventManager
from app.ui.models.meta import Meta
from app.ui.dialogs.gen_lesson_dialog import GenLessonDialog
from app.ui.components.sort_bar import SortBar
from app.ui.states.state_lesson import (
    State_Lesson, 
    FAV_LESSON,
)

class Tab_Lesson_List:
    def __init__(
        self, 
        em: EventManager,
        state_lesson: State_Lesson, 
        gen_lesson_dialog: GenLessonDialog,
    ):

        self.em = em
        self.state_lesson = state_lesson
        
        # Sorting and search bar
        with gr.Row(scale=0, elem_classes=["sort-buttons-bar"]):
            # Sort bar
            SortBar(em, state_lesson)
            # Search box
            search_box = gr.Textbox("", elem_classes=["search-box"], max_lines=1, scale=0, min_width=200, container=False, placeholder="Search")
        
        # list of lessons
        with gr.Row(scale=0, elem_id="lesson-list"):
            @gr.render(inputs=[state_lesson.metas, state_lesson.sort_by, search_box], show_progress="hidden")
            def render_tab(lessons: dict[str, Meta], sort_by: str, search: str):

                # Reorganize lessons, including sorting and filtering
                sorted_lessons = state_lesson.reorganize_lessons(
                    lessons,
                    sort_by, 
                    search,
                )

                # Iterate through all lessons and display them as cards
                for meta in sorted_lessons:
                    self.render_card(meta)

            # "+": The add button. The last item of the list 
            with gr.Column(variant="panel", elem_id="card-item-fav", scale=0):
                add_btn = gr.Button("➕", variant="secondary", elem_id="card-click-button-fav") 
                gen_lesson_dialog.attach(add_btn)

    def render_card(
        self, 
        meta: Meta
    ):
        """
        Render a card item(a lesson entry).
        """
        lesson_name = meta.name

        # Wrapper
        with gr.Column(variant="panel", elem_id="card-item", scale=0, key=meta.name):
            
            # Difficulty on the top right.
            if lesson_name != FAV_LESSON:
                gr.HTML(value=f'{meta.gen_params.difficulty}', elem_id=f"card-difficulty-{meta.gen_params.difficulty}")
                    
            # Card title = lesson name
            with gr.Row(scale=0, elem_classes=["card-name-wrapper"]):
                if lesson_name != FAV_LESSON:
                    gr.Markdown(lesson_name, elem_classes=["card-name"], scale=0, line_breaks=True)
                else:
                    gr.Markdown(f"<span style='font-size:30px;'>🌟</span><br>{lesson_name}", elem_classes=["card-name"], scale=0, line_breaks=True)

            # Meta information
            gr.Markdown(f"{meta.gen_params.source_language}", elem_id="card-meta-lang", scale=0)
            gr.Markdown(f"⫶☰ {meta.correct_count}/{meta.total}", elem_id="card-meta-inf", scale=0)
            if lesson_name != FAV_LESSON:
                gr.Markdown(f"★ {meta.favourite_count}", elem_id="card-meta-fav", scale=0)

            # An invisible button covers the entire card to trigger the card's click event.
            choose_lesson_outs = self.em.trigger_outputs(["choose-lesson"])
            item_btn = gr.Button("", elem_id="card-click-button")
            item_btn.click(
                partial(self.on_choose_lesson, meta),
                inputs=[self.state_lesson.cur_meta],
                outputs=[
                    self.state_lesson.cur_meta,
                    self.state_lesson.cur_sheet,
                    self.state_lesson.m_progress_idx,
                    *choose_lesson_outs,
                ],
                show_progress="hidden",
            )

    def on_choose_lesson(
        self, 
        meta: Meta,
        cur_meta: Meta,
    ) -> tuple:

        if cur_meta == meta:
            return gr.skip()
        
        print(f"Choose lesson: {meta.name}")
        self.state_lesson.save_cache(
            cur_lesson = meta.name,
        )
        sheet = self.state_lesson.load_sheet(meta.name)
        return (
            meta,
            sheet,
            meta.progress_idx,
            *self.em.trigger(["choose-lesson"], meta, sheet),
        )
