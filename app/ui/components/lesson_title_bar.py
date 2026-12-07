import gradio as gr

from app.managers.event_manager import EventManager
from app.ui.dialogs.confirm_dialog import ConfirmDialog, ConfirmDialogData
from app.ui.models.meta import Meta
from app.ui.states.state_lesson import State_Lesson, FAV_LESSON
from app.utils.sheet import Sheet

class LessonTitleBar:

    def __init__(
        self,
        em: EventManager,
        state_lesson: State_Lesson, 
        confirm_dialog: ConfirmDialog,
    ):
        self.em = em
        self.state_lesson = state_lesson
        self.confirm_dialog = confirm_dialog
        
        with gr.Row(elem_classes=["lesson-title-bar"]):
            # back button
            self.exit_btn = gr.Button("↩", variant="secondary", size="sm", elem_classes=["exit-button"], scale=0)

            # edit name button
            with gr.Column(scale=0, min_width=40):
                self.rename_btn = gr.Button("✏️", elem_id="rename-btn")

            # lesson name
            self.c_name = gr.Markdown(scale=1, elem_classes=["lesson-title"])
            
            # meta info
            common_params = { "scale": 0, "elem_classes": ["lesson-meta"], "max_lines": 1, "container": False }
            self.c_learning = gr.Textbox(**common_params)
            self.c_difficulty = gr.Textbox(**common_params)
            self.c_page = gr.Textbox(**common_params)
            self.c_passed = gr.Textbox(**common_params)
            self.c_favourite = gr.Textbox(**common_params)

            # delete lesson button
            self.del_btn = gr.Button("⛔", scale=0, elem_classes=["lesson-delete-btn"])

        self.register_rendering_events()
        self.register_dialogs()
        self.em.add_event_register_fn(self.register_events)

    def register_rendering_events(self):
        fn, outputs = self.em.on(["choose-lesson"],
            fn=self.on_change_m_name,
            outputs=[
                self.c_name,
                self.c_learning,
                self.c_difficulty,
                self.c_favourite,
                self.rename_btn,
                self.del_btn,
            ],
        )
        self.state_lesson.m_name.change(
            fn,
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )
    
        fn, outputs = self.em.on(["choose-lesson"],
            fn=self.on_change_m_page,
            outputs=[self.c_page],
        )
        self.state_lesson.add_switch_page_event(
            fn,
            outputs=outputs,
        )

        fn, outputs = self.em.on(["choose-lesson"],
            fn=self.on_change_m_correct_count,
            outputs=[self.c_passed],
        )
        self.state_lesson.m_correct_count.change(
            fn,
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )

        fn, outputs = self.em.on(["choose-lesson"],
            fn=self.on_change_m_favourite_count,
            outputs=[self.c_favourite],
        )
        self.state_lesson.m_favourite_count.change(
            fn,
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet],
            outputs=outputs,
            show_progress="hidden",
            queue=False,
        )

    def register_events(self):
        self.exit_btn.click(
            self.on_exit_lesson, 
            inputs=[self.state_lesson.cur_meta, self.state_lesson.metas, self.state_lesson.pending_uppdate_meta], 
            outputs=[
                self.state_lesson.metas, 
                self.state_lesson.pending_uppdate_meta,
                self.state_lesson.cur_meta,
                self.state_lesson.cur_sheet,
                *self.em.trigger_outputs(["exit-lesson"]),
            ],
            show_progress="hidden",
        )

    def register_dialogs(self):

        # for rename button
        self.confirm_dialog.attach(
            trigger=self.rename_btn,
            on_click_fn = lambda cur_meta: ConfirmDialogData(
                textbox=cur_meta.name,
                message=f"Rename current lesson",
                confirm_text="Confirm",
                cancel_text="Cancel",
                danger=True,
                confirm_fn=self.on_rename_lesson, 
                confirm_inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet, self.state_lesson.metas],
                confirm_outputs=[
                    self.state_lesson.cur_sheet, 
                    self.state_lesson.metas,
                    *self.state_lesson.update_meta_outputs(),
                    self.confirm_dialog.error,
                ], 
            ),
            inputs=[self.state_lesson.cur_meta],
        )

        # for delete button
        self.confirm_dialog.attach(
            trigger=self.del_btn, 
            on_click_fn = lambda cur_meta: ConfirmDialogData(
                message=f"Are you sure you want to delete <br>\"<span>{cur_meta.name}</span>\" ? <br>This action cannot be undone!",
                confirm_text="Delete",
                cancel_text="Cancel",
                danger=True,
                confirm_fn=self.on_delete_lesson, 
                confirm_inputs=[self.state_lesson.cur_meta, self.state_lesson.metas, self.state_lesson.pending_uppdate_meta],
                confirm_outputs=[
                    self.state_lesson.metas, 
                    self.state_lesson.pending_uppdate_meta,
                    self.state_lesson.cur_meta,
                    self.state_lesson.cur_sheet,
                    *self.em.trigger_outputs(["exit-lesson"]),
                ], 
            ),
            inputs=[self.state_lesson.cur_meta],
        )

    # region Rendering events
     
    def on_change_m_name(
        self,
        meta: Meta,
        sheet: Sheet
    ) -> tuple:

        is_FAV_LESSON = meta.name == FAV_LESSON
        return (
            gr.update(value=meta.name, elem_id="fav-title" if is_FAV_LESSON else ""), # c_name
            gr.update(value=f"Learning: {meta.gen_params.source_language}", visible=not is_FAV_LESSON), # c_learning
            gr.update(value=f"Difficulty: {meta.gen_params.difficulty}", visible=not is_FAV_LESSON), # c_difficulty
            gr.update(visible=not is_FAV_LESSON), # c_favourite
            gr.update(render=not is_FAV_LESSON), # rename_btn
            gr.update(visible=not is_FAV_LESSON), # del_btn
        )
    
    def on_change_m_page(
        self,
        meta: Meta,
        sheet: Sheet,
    ):
        return f"Page: {meta.progress_idx + 1}"

    def on_change_m_correct_count(
        self,
        meta: Meta,
        sheet: Sheet,
    ):
        return f"⫶☰ Passed: {meta.correct_count} / {meta.total}"

    def on_change_m_favourite_count(
        self,
        meta: Meta,
        sheet: Sheet,
    ):
        return f"★ Favourite: {meta.favourite_count}"

    # endregion Rendering events
    
    # region Click events

    def on_rename_lesson(
        self, 
        new_name: str,
        cur_meta: Meta,
        cur_sheet: Sheet,
        metas: dict[str, Meta],
    ) -> tuple:

        if not self.state_lesson.check_name_available(new_name):
            return (
                gr.skip(), 
                gr.skip(),
                *self.state_lesson.update_meta(cur_meta), 
                gr.update(value=f"Name `{new_name}` already exists!", visible=True),
            )

        old_name = cur_meta.name
        self.state_lesson.rename_sheet(cur_sheet, new_name)
        new_meta = self.state_lesson.rename_meta(cur_meta, new_name)

        new_metas = {
            k: v
            for k, v in metas.items()
            if k != old_name
        }
        new_metas[new_meta.name] = new_meta

        gr.Info(f"Renamed Lesson `{old_name}` to `{new_name}`")
        return (
            cur_sheet, 
            new_metas,
            *self.state_lesson.update_meta(new_meta), 
            gr.update(value=""),
        )

    def on_exit_lesson(
        self, 
        cur_meta: Meta, 
        metas: dict, 
        pending_update_meta:tuple
    ) -> tuple:

        if not cur_meta:
            return gr.skip()
        
        # refresh lessons list with the updated meta
        new_metas = metas.copy() 
        if cur_meta.name in new_metas: # It's possible being deleted
            new_metas[cur_meta.name] = cur_meta

        # update all the pending meta that are changed by setting Favourites
        if len(pending_update_meta) > 0:
            for name in pending_update_meta:
                new_metas[name] = self.state_lesson.load_meta(name)

        # reset current lesson to empty, back to the lessons list
        self.state_lesson.save_cache(
            cur_lesson=""
        )

        return (
            new_metas, # metas
            (), # pending_update_meta
            None, # cur_meta
            gr.skip(), # cur_sheet
            *self.em.trigger(["exit-lesson"]), # exit
        )
    
    def on_delete_lesson(
        self, 
        cur_meta: Meta, 
        metas: dict, 
        pending_update_meta:tuple
    ) -> tuple:

        if not cur_meta:
            return gr.skip()

        # delete
        lesson_name = cur_meta.name
        del metas[lesson_name]
        self.state_lesson.delete_sheet(lesson_name)
        self.state_lesson.delete_meta(lesson_name)
        gr.Info(f"⛔ Lesson {lesson_name} deleted successfully! ⛔")

        # perform exit
        return self.on_exit_lesson(
            metas=metas,
            cur_meta=cur_meta,
            pending_update_meta=pending_update_meta,
        )

    # endregion Click events
    