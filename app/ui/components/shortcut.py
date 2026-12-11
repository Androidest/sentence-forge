import gradio as gr
from app.utils.types import KeyCode

class Shortcut:
    BINDED_KEYS: dict[KeyCode, str] = {}

    def __init__(
        self, 
        key_mapping: dict[KeyCode, str],
    ):
        """
        To setup shortcuts for buttons.
            key_mapping: is a dictionary with keys as KeyCode and value as the button's elem_id
        """
        for code, elem_id in key_mapping.items():
            if code not in KeyCode.__args__:
                raise ValueError(f"Invalid KeyCode={code} for button elem_id={elem_id}")
            if code in self.BINDED_KEYS:
                raise ValueError(f"Duplicate binding! KeyCode={code} for button elem_id={elem_id}.\nExisting shortcut binding: {code}->{self.BINDED_KEYS[code]}")
            self.BINDED_KEYS[code] = elem_id

        gr.HTML("", elem_classes=["script"], js_on_load=f'window.setShortcut({key_mapping})')