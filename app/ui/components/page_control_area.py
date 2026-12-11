import gradio as gr
import random
import asyncio
from functools import partial

from app.managers.event_manager import EventManager
from app.ui.dialogs.confirm_dialog import ConfirmDialog, ConfirmDialogData
from app.ui.dialogs.lesson_gen_info_dialog import LessonGenInfoDialog
from app.ui.models.meta import Meta
from app.ui.states.state_tts import State_TTS
from app.ui.states.state_lesson import State_Lesson, FAV_LESSON
from app.utils.sheet import Sheet
from app.workflow._core_.tts_config import TTSConfig
from app.utils.paths import PATH_AUDIO
from app.utils.tools import to_safe_filename
from app.ui.components.shortcut import Shortcut
from app.utils.types import KeyCode

class PageControlArea:
    def __init__(
        self, 
        em: EventManager,
        state_lesson: State_Lesson, 
        state_tts: State_TTS, 
        confirm_dialog: ConfirmDialog, 
        lesson_gen_info_dialog: LessonGenInfoDialog,
    ):
        self.em = em
        self.state_tts = state_tts
        self.state_lesson = state_lesson
        shorcuts: dict[KeyCode, str] = {}

        # control panel
        with gr.Row(min_height=10, elem_classes=["button-bar"]):
            # visible = meta.name != FAV_LESSON
            with gr.Column(scale=0, min_width=50) as self.info_btn_wrapper: 
                self.info_btn = gr.Button("🛈︎")
            with gr.Column(scale=0, min_width=50):
                self.restart = gr.Button("↺")
            with gr.Column(scale=0, min_width=100):
                # interactive=progress_idx > 0
                self.prev_btn = gr.Button("▲", elem_id="prev-btn")
                shorcuts["ArrowUp"] = "prev-btn"
            with gr.Column(scale=0, min_width=120):
                self.submit_btn = gr.Button("↪] submit ", elem_classes=["submit-button"])
            with gr.Column(scale=0, min_width=100):
                # interactive=progress_idx < len(sheet)-1
                self.next_btn = gr.Button("▼", elem_id="next-btn")
                shorcuts["ArrowDown"] = "next-btn"
            with gr.Column(scale=0, min_width=50):
                # visible = meta.name != FAV_LESSON, elem_classes="favourite-on" if is_favourite else "favourite-off"
                self.fav_toggle_btn = gr.Button("★") 
                # visible = meta.name == FAV_LESSON
                self.fav_del_btn = gr.Button("★", elem_classes="favourite-on")
            with gr.Column(scale=0, min_width=50):
                self.hint = gr.Button("💡")

        # audio control panel
        # visible=is_passed
        with gr.Row(min_height=10, elem_classes=["button-bar"]) as self.audio_ctrl_panel:
            with gr.Column(scale=0, min_width=150):
                self.read = gr.Button("🕪 read (End)", elem_id="read")
                shorcuts["End"] = "read"
            with gr.Column(scale=0, min_width=150):
                # not interactive after switching pages, but becomes interactive once the `speak` button is clicked
                self.regenerate_read = gr.Button("🕪 re-generate", interactive=False)

        # audio output panel, not visible after switching pages, but becomes visible once the `speak` button is clicked
        self.audio_out = gr.Audio(
            label="", 
            interactive=False, 
            autoplay=True, 
            show_label=False, 
            container=False,
            editable=False,
            buttons=[],
        )

        Shortcut(key_mapping=shorcuts)
        self.register_rendering_events()
        self.register_dialogs(
            lesson_gen_info_dialog=lesson_gen_info_dialog, 
            confirm_dialog=confirm_dialog,
        )
        em.add_event_register_fn(self.register_events)

    def register_rendering_events(self):

        self.em.on(["choose-lesson"],
            fn=self.on_choose_lesson,
            outputs=[
                self.info_btn_wrapper, 
                self.fav_toggle_btn, 
                self.fav_del_btn
            ],
        )

        self.em.on(["meta-is_favourite", "choose-lesson"],
            fn=self.on_change_is_favourite,
            outputs=[self.fav_toggle_btn],
        )

        self.em.on(["meta-progress_idx", "choose-lesson"],
            fn=self.on_change_progress_idx,
            outputs=[
                self.prev_btn, 
                self.next_btn, 
                self.audio_out, 
                self.read, 
                self.regenerate_read,
            ],
        )

        self.em.on(["meta-is_passed", "choose-lesson"],
            fn=self.on_change_is_passed,
            outputs=[self.audio_ctrl_panel],
        )

        self.em.on(["hint"],
            fn=self.on_change_hint,
            outputs=[
                self.hint,
                self.prev_btn,
                self.next_btn,
                self.restart,
                self.submit_btn,
            ],
        )

    def register_dialogs(
        self,
        lesson_gen_info_dialog: LessonGenInfoDialog,
        confirm_dialog: ConfirmDialog,
    ):
        lesson_gen_info_dialog.attach(self.info_btn)

        confirm_dialog.attach(
            trigger=self.fav_del_btn,
            on_click_fn=lambda : ConfirmDialogData(
                message="Are you sure you want to remove this from <br><span>'Favourite'?</span>",
                confirm_text="Sure",
                cancel_text="Cancel",
                danger=True,
                confirm_fn=self.on_delete_favourite, 
                confirm_inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet, self.state_lesson.pending_uppdate_meta], 
                confirm_outputs=[
                    self.state_lesson.cur_meta,
                    *self.em.trigger_outputs([
                        "meta-is_favourite", 
                        "meta-is_passed",
                        "meta-fav_count", 
                        "meta-correct_count",
                        "meta-total", 
                        "meta-progress_idx",
                    ]),
                    self.state_lesson.pending_uppdate_meta, 
                    self.state_lesson.cur_sheet
                ]
            ),
        )

    def register_events(self):

        # ========= restart ========
        self.restart.click(
            self.on_click_restart, 
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet], 
            outputs=[
                self.state_lesson.cur_meta,
                self.state_lesson.m_progress_idx,
                *self.em.trigger_outputs(["meta-progress_idx", "meta-is_favourite", "meta-is_passed", "meta-correct_count"]),
            ],
            show_progress="hidden",
        )

        # ======= prev and next ===========
        self.prev_btn.click(
            partial(self.on_switch_page, -1), 
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet], 
            outputs=[
                self.state_lesson.cur_meta,
                self.state_lesson.m_progress_idx,
                *self.em.trigger_outputs(["meta-progress_idx", "meta-is_favourite", "meta-is_passed"]),
            ],
            show_progress="hidden",
        )
        self.next_btn.click(
            partial(self.on_switch_page, +1), 
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet], 
            outputs=[
                self.state_lesson.cur_meta,
                self.state_lesson.m_progress_idx,
                *self.em.trigger_outputs(["meta-progress_idx", "meta-is_favourite", "meta-is_passed"]),
            ],
            show_progress="hidden",
        )

        # ======== favourite ========
        self.fav_toggle_btn.click(
            self.on_click_favourite_origin, 
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet, self.state_lesson.pending_uppdate_meta], 
            outputs=[
                self.state_lesson.cur_meta,
                *self.em.trigger_outputs(["meta-is_favourite", "meta-fav_count"]), 
                self.state_lesson.pending_uppdate_meta
            ],
            show_progress="hidden",
        )

        # ======= audio ========
        self.read.click(
            partial(self.on_click_read, False),
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet, self.state_tts.configs, self.state_tts.cur_model],
            outputs=[self.audio_out, self.read, self.regenerate_read],
            show_progress="hidden",
        )

        self.regenerate_read.click(
            partial(self.on_click_read, True),
            inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet, self.state_tts.configs, self.state_tts.cur_model],
            outputs=[self.audio_out, self.read, self.regenerate_read],
            show_progress="hidden",
        )

        self.audio_out.pause(
            self.on_audio_pause,
            outputs=[self.audio_out, self.read, self.regenerate_read],
            show_progress="hidden",
            queue=False,
        )

    def register_dynamic_events(
        self,
        words: list[str],
        input_boxes: list[gr.Textbox],
    ):
        # hint
        self.hint.click(
            partial(self.on_click_hint, words),
            inputs=[*input_boxes],
            outputs=[
                *self.em.trigger_outputs(["hint"]),
                *input_boxes,
            ],
            show_progress="hidden",
            key="hint",
            queue=True,
        )

        # submit events
        submit_fn = partial(self.on_click_submit, words)
        inputs=[self.state_lesson.cur_meta, self.state_lesson.cur_sheet, *input_boxes]
        outputs=[
            self.state_lesson.cur_meta,
            self.state_lesson.m_progress_idx,
            *self.em.trigger_outputs(["input-error"]),
            *self.em.trigger_outputs(["meta-is_passed", "meta-correct_count"]),
            *self.em.trigger_outputs(["meta-progress_idx", "meta-is_favourite"]), 
            *input_boxes,
            self.submit_btn,
        ]

        for i, tb in enumerate(input_boxes):
            tb.submit(
                submit_fn, 
                inputs=inputs, 
                outputs=outputs,
                show_progress="hidden",
                key=tb.key,
                queue=True,
                trigger_mode="once", # force the submit function to be called once at a time.
            )
            
        self.submit_btn.click(
            submit_fn,
            inputs=inputs, 
            outputs=outputs,
            show_progress="hidden",
            key="submit",
            queue=True,
            trigger_mode="once",
        )

    # region Rendering Events

    def on_choose_lesson(
        self, 
        meta: Meta,
        sheet: Sheet,
    ):  
        is_fav_lesson = meta.name == FAV_LESSON
        return (
            gr.update(visible=not is_fav_lesson),
            gr.update(visible=not is_fav_lesson),
            gr.update(visible=is_fav_lesson),
        )

    def on_change_is_favourite(
        self, 
        meta: Meta,
        sheet: Sheet,
    ): 
        is_favourite = self.state_lesson.is_phrase_favourite(meta, meta.progress_idx)
        return gr.update(elem_classes="favourite-on" if is_favourite else "favourite-off")

    def on_change_progress_idx(
        self, 
        meta: Meta,
        sheet: Sheet,
    ): 
        return (
            gr.update(interactive=meta.progress_idx > 0), # prev_btn, 
            gr.update(interactive=meta.progress_idx < len(sheet)-1), # next_btn
            None, # audio_out
            gr.update(interactive=True), # read
            gr.update(interactive=False), # regenerate_read
        )

    def on_change_is_passed(
        self, 
        meta: Meta,
        sheet: Sheet,
    ): 
        is_passed = self.state_lesson.is_phrase_passed(meta, meta.progress_idx)
        return gr.update(visible=is_passed)

    def on_change_hint(
        self, 
        in_progress: bool,
    ) -> tuple: 
        return (
            gr.update(interactive=not in_progress), 
            gr.update(interactive=not in_progress), 
            gr.update(interactive=not in_progress), 
            gr.update(interactive=not in_progress), 
            gr.update(interactive=not in_progress), 
        )

    # endregion Rendering Events
    
    # region Normal Events

    def on_click_restart(
        self, 
        meta: Meta,
        sheet: Sheet,
    ):
        self.state_lesson.reset_meta(meta)
        meta = self.state_lesson.save_meta(meta)
        return (
            meta,
            meta.progress_idx,
            *self.em.trigger(["meta-progress_idx", "meta-is_favourite", "meta-is_passed", "meta-correct_count"], meta, sheet)
        )
 
    def on_switch_page(
        self, 
        offset: int,
        meta: Meta,
        sheet: Sheet,
    ):
        meta = self.state_lesson.save_meta(meta, progress_idx=meta.progress_idx + offset)
        return (
            meta,
            meta.progress_idx,
            *self.em.trigger(["meta-progress_idx", "meta-is_favourite", "meta-is_passed"], meta, sheet),
        )

    def on_click_favourite_origin(
        self, 
        origin_meta: Meta, 
        sheet: Sheet, 
        pendind_update_meta: tuple
    ):
        origin_meta = origin_meta.model_copy()
        if not self.state_lesson.is_phrase_favourite(origin_meta, origin_meta.progress_idx):
            self.state_lesson.save_favourite(
                val=sheet[origin_meta.progress_idx].to_dict(),
                meta=origin_meta, 
                idx=origin_meta.progress_idx,
            )

        else:
            self.state_lesson.delete_favourite(
                en_key=sheet[origin_meta.progress_idx, "SRC"],
                meta=origin_meta,
                idx=origin_meta.progress_idx,
                is_origin=True,
            )

        pendind_update_meta = (*pendind_update_meta, FAV_LESSON)
        return (
            origin_meta,
            *self.em.trigger(["meta-is_favourite", "meta-fav_count"], origin_meta, sheet), 
            pendind_update_meta,
        )

    def on_delete_favourite(
        self,
        fav_meta: Meta, 
        fav_sheet: Sheet, 
        pendind_update_meta: tuple
    ):
        fav_meta = fav_meta.model_copy()
        fav_sheet, pending_origin = self.state_lesson.delete_favourite(
            en_key=fav_sheet[fav_meta.progress_idx, "SRC"],
            meta=fav_meta,
            idx=fav_meta.progress_idx,
            is_origin=False,
        )
        if pending_origin != None:
            pendind_update_meta = (*pendind_update_meta, pending_origin)

        return (
            fav_meta,
            *self.em.trigger([
                "meta-is_favourite", 
                "meta-is_passed",
                "meta-fav_count", 
                "meta-correct_count",
                "meta-total", 
                "meta-progress_idx",
            ], fav_meta, fav_sheet), 
            pendind_update_meta, 
            fav_sheet,
        )

    async def on_click_read(
        self,
        regenerate: bool,
        meta: Meta,
        cur_sheet: Sheet,
        tts_configs: list[TTSConfig],
        cur_model: int,
    ):
        yield (
            gr.update(value=None, playback_position=0), 
            gr.update(interactive=False),
            gr.update(interactive=False),
        )
        await asyncio.sleep(0.02)
        
        if cur_model < 0 or cur_model >= len(tts_configs):
            gr.Warning("Currently, no TTS model is selected!")
            return

        src_sentence = cur_sheet[meta.progress_idx, "SRC"]
        print(f"Reading: {src_sentence}")

        model_config = tts_configs[cur_model]
        filename = to_safe_filename(src_sentence)
        filepath = PATH_AUDIO/f"{filename}.{model_config.voice_id}.wav"

        if not filepath.exists() or regenerate:
            from app.workflow._core_.tts_runtime import TTSRuntime
            runtime = TTSRuntime(model_config)
            model = runtime.get_model()
            data = model.synthesize(src_sentence)
            yield (
                gr.update(value=data, playback_position=0), 
                gr.skip(),
                gr.skip(),
            )
            runtime.save_audio(data, filepath)
        else:
            with open(filepath, "rb") as f:
                data = f.read()
            yield (
                gr.update(value=data, playback_position=0), 
                gr.skip(),
                gr.skip(),
            )

    def on_audio_pause(self):
        return (
            gr.update(playback_position=0),
            gr.update(interactive=True), 
            gr.update(interactive=True), 
        )

    # endregion Normal Events

    # region Dynamic Input Events
    # async can prevent the event from duplicate calling
    async def on_click_submit(
        self, 
        words: list[str], 
        meta: Meta, 
        sheet: Sheet,
        *inputs: gr.Component,
    ):
        new_meta = meta
        is_passed_outs = self.em.skip_trigger(["meta-is_passed", "meta-correct_count"])
        switch_page_outs = self.em.skip_trigger(["meta-progress_idx", "meta-is_favourite"])
        is_next_page = False

        error = self.validate_inputs(inputs, words)

        if error == "":
            is_passed = self.state_lesson.is_phrase_passed(meta, meta.progress_idx)

            if not is_passed:
                self.state_lesson.set_pass_phrase(meta, meta.progress_idx, True)
                new_meta = self.state_lesson.save_meta(meta)
                is_passed_outs = self.em.trigger(["meta-is_passed", "meta-correct_count"], new_meta, sheet)
            else:
                # If this page is already passed, this `submit` will switch to the next page.  
                new_meta = self.state_lesson.save_meta(meta, progress_idx=meta.progress_idx + 1)
                is_passed_outs = self.em.trigger(["meta-is_passed", "meta-correct_count"], new_meta, sheet)
                switch_page_outs = self.em.trigger(["meta-progress_idx", "meta-is_favourite"], new_meta, sheet)
                is_next_page = True

        yield (
            new_meta,
            new_meta.progress_idx,
            *self.em.trigger(["input-error"], error),
            *is_passed_outs, 
            *switch_page_outs, 
            *[ gr.update(interactive=not is_next_page) for i in range(len(inputs)) ], 
            gr.update(interactive=True),
        )

    async def on_click_hint(
        self, 
        words: list[str], 
        *inputs: list[str],
    ):
        yield (
            *self.em.trigger(["hint"], True),
            *[ gr.update(interactive=False) for _ in inputs ],
        )
        
        candidate = []
        for i, (word, in_word) in enumerate(zip(words, inputs)):
            if word != in_word:
                candidate.append((i, word))

        if not candidate:
            yield (
                *self.em.trigger(["hint"], False),
                *[ gr.skip() for _ in inputs ],
            )
            return

        chosen_word = random.sample(candidate, 1)
        out_inputs = [ gr.update(interactive=False) ] * len(inputs)
        for (i, word) in chosen_word:
            masked_word = self.state_lesson.random_mask_word(word, mask_ratio=0.6)
            out_inputs[i] = gr.update(value=masked_word, interactive=False, elem_id="word-wrapper")

        yield (
            *self.em.skip_trigger(["hint"]),
            *out_inputs,
        )

        await asyncio.sleep(3)

        out_inputs = []
        for i, in_word in enumerate(inputs):
            out_inputs.append(gr.update(value=in_word, interactive=True, elem_id=""))

        yield (
            *self.em.trigger(["hint"], False),
            *out_inputs,
        )

    @staticmethod
    def validate_inputs(
        inputs: list[str], 
        words: list[str], 
    ) -> str:
        
        message = ""
        incorrect_count = 0
        case_incorrect_count = 0

        for w, iw in zip(words, inputs):
            if iw == "":
                message = "Please fill in all the blanks. "
            elif iw != w:
                incorrect_count += 1
                if iw.lower() == w.lower():
                    case_incorrect_count += 1

        if case_incorrect_count > 0:
            if case_incorrect_count == 1:
                message += f"{case_incorrect_count} word has case issue. "
            else:
                message += f"{case_incorrect_count} words have case issue. "

        incorrect_count = incorrect_count - case_incorrect_count
        if incorrect_count > 0:
            if incorrect_count == 1:
                message += f"{incorrect_count} word is incorrect."
            else:
                message += f"{incorrect_count} words are incorrect."

        return message

    # endregion Dynamic Input Events