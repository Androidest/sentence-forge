from typing import Callable, Literal

ProviderType = Literal[
    "openai", 
    "deepseek", 
    "anthropic",
    "huggingface",
    "ollama",
    "azure_openai",
    "mistralai",
    "nvidia",
]

TTSProviderType = Literal[
    "openai", 
    "deepseek", 
    "doubao",
]

CEFRLevel = Literal[
    "A1",
    "A2",
    "B1",
    "B2",
    "C1",
    "C2",
]

Language = Literal[
    "English",
    "Indonesian",
    "Chinese",
    "Spanish",
]

LANG_OPTIONS = Literal["--", Language]

SORTING_OPTIONS = Literal["Z → A", "A → Z", "latest", "oldest"]

Event = Literal[
    "choose-lesson",
    "exit-lesson",
    "meta-name", 
    "meta-progress_idx", 
    "meta-is_passed", 
    "meta-is_favourite",
    "meta-correct_count",
    "meta-fav_count",
    "meta-total",
    "input-error",
    "hint",
]

KeyCode = Literal[
    "Unidentified", "Alt", "CapsLock", "Control", "Fn", "ScrollLock",
    "Shift", "Symbol", "Enter", "Tab", "ArrowDown", "ArrowLeft",
    "ArrowRight", "ArrowUp", "Home", "End", "PageUp", "PageDown",
    "Backspace", "Clear", "Copy", "Cut", "Delete",
    "Insert", "Paste", "Redo", "Undo", "Accept", "Again", "Cancel",
    "ContextMenu", "Escape", "Execute", "Find", "Help", "Select",
    "ZoomIn", "ZoomOut",
    "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12",
]