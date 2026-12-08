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
