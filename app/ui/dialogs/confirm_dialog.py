from typing import Callable
from pydantic import BaseModel, Field, ConfigDict
import gradio as gr
from functools import partial

class ConfirmDialogData(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    # display data
    textbox: str|None = Field(default=None)
    message: str = Field(default="Are you sure?")
    confirm_text: str = Field(default="Confirm")
    cancel_text: str = Field(default="Cancel")
    danger: bool = Field(default=True)
    # confirm button
    confirm_fn: Callable|None = Field(default=None)
    confirm_inputs: list[gr.State] = Field(default_factory=list)
    confirm_outputs: list[gr.State|gr.Component] = Field(default_factory=list)
    # cancel button
    cancel_fn: Callable = Field(default=lambda: None)
    cancel_inputs: list[gr.State] = Field(default_factory=list)
    cancel_outputs: list[gr.State] = Field(default_factory=list)

class ConfirmDialog:
    def __init__(self):
        self.data = gr.State(value=None)

        with gr.Group(visible=False, elem_classes=["dialog-overlay"]) as self.panel:
            with gr.Column(elem_classes=["dialog-panel"]):
                self.msg = gr.Markdown(scale=0)
                self.textbox = gr.Textbox(show_label=False, interactive=True, visible=False)
                self.error = gr.Markdown(value="", scale=0, elem_id="dialog-error", visible=False)

                with gr.Row():
                    self.confirm_btn = gr.Button(
                        scale=1,
                        min_width=80,
                        elem_classes=[
                            "dialog-confirm-btn",
                            "dialog-confirm-normal"
                        ],
                    )
                    
                    self.cancel_btn = gr.Button(
                        scale=1,
                        min_width=80,
                        elem_classes=["dialog-cancel-btn"],
                    )

            @gr.render(inputs=[self.data], show_progress="hidden")
            def render(data: ConfirmDialogData):
                if not data:
                    return

                inputs = data.confirm_inputs
                if data.textbox:
                    inputs = [self.textbox] + inputs
                
                self.confirm_btn.click(
                    fn=data.confirm_fn,
                    inputs=inputs,
                    outputs=data.confirm_outputs,
                    show_progress="hidden",
                    key="ConfirmDialog.confirm",
                ).success(
                    fn=lambda error: gr.update(visible=error!=""),
                    inputs=[self.error],
                    outputs=[self.panel],
                )
        
                self.cancel_btn.click(
                    fn=data.cancel_fn,
                    inputs=data.cancel_inputs,
                    outputs=data.cancel_outputs,
                    show_progress="hidden",
                    key="ConfirmDialog.cancel",
                ).success(
                    fn=lambda: gr.update(visible=False),
                    inputs=None,
                    outputs=[self.panel],
                )

    def attach(
            self, 
            trigger: gr.Button, 
            on_click_fn: Callable[..., ConfirmDialogData],
            inputs=[],
        ):

        """
        attach the confirm dialog to a trigger button. 
        When the target button is clicked,
        the confirm dialog will be displayed.
        So the target button shouldn't have any other click events attached.

        trigger: 
            the trigger button that will display the confirm dialog.
        on_click_fn:
            Will be called after the trigger button is clicked
            params: 
                Depends on the given `inputs` list.
            return:
                Should return a ConfirmDialogData object.
        inputs:
            List of gradio.components to use as inputs. If the function takes no inputs, this should be an empty list.
        """
        trigger.click(
            fn=partial(self.on_active, on_click_fn),
            inputs=inputs,
            outputs=self.on_active_outputs(),
            show_progress="hidden",
        )

    def on_active(
        self, 
        on_click_fn: Callable[..., ConfirmDialogData],
        *args,
    ) -> ConfirmDialogData:
        """
        Triggers when the trigger button is clicked.
        The given `on_click_fn` will generate a ConfirmDialogData object.
        Then, this data will be used to update the rendering of the dialog.
        """
        data = on_click_fn(*args)
        return (
            data,
            gr.update(visible=True),
            gr.update(value=data.textbox, visible=data.textbox != None),
            gr.update(value=data.message, elem_classes=["dialog-message-tb" if data.textbox else "dialog-message" ]),
            gr.update(value=data.confirm_text),
            gr.update(value=data.cancel_text, elem_id="dialog-confirm-dark" if data.danger else "dialog-confirm-normal"),
            gr.update(value="", visible=False),
        )

    def on_active_outputs(self):
        """
        Returns the components pending for the updates returnd by `on_active`
        """
        return (
            self.data,
            self.panel,
            self.textbox,
            self.msg,
            self.confirm_btn,
            self.cancel_btn,
            self.error,
        )
