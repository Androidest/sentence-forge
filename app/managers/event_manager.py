from __future__ import annotations
from typing import Callable
import gradio as gr
import inspect
import ast
from typing import get_type_hints
import textwrap

from app.utils.types import Event

EventFunction = Callable[..., tuple[any]]

class GREvent:
    def __init__(self):
        self.params: list = None
        self.fns: list[EventFunction] = []
        self.outputs: list[gr.Component] = []

class EventManager:

    def __init__(self, debug: bool):
        self.debug = debug
        self._event_register_fns: list[Callable] = []
        self._events: dict[Event, GREvent] = {}

    # region Register Functions Managing

    def add_event_register_fn(
        self,
        fn=Callable,
    ):
        self._event_register_fns.append(fn)

    def execute_event_register_fns(self):
        for fn in self._event_register_fns:
            fn()

    # endregion Register Functions Managing

    # region Event Managing

    def on(
        self,
        keys: list[Event],
        fn: EventFunction,
        outputs: list[gr.Component],
    ):
        if not isinstance(keys, list):
            raise ValueError(f"[Event.on] The `keys` should be a list of event names.")
        
        for key in keys:

            if self.debug:
                # validate key
                if key not in Event.__args__:
                    raise ValueError(f"[Event.on key=`{key}`] The key is not valid. \nShould be one of these: {Event.__args__}")
                
                # validate function return
                ret_count = self._count_return_slots(fn)
                if ret_count == -1:
                    raise ValueError(
                        f"[Event.on k={key}] The function ({fn}) has inconsistent return arity."
                    )
                if len(outputs) != ret_count:
                    raise ValueError(
                        f"[Event.on k={key}] The function ({fn}) will return ({ret_count}). \n"
                        f"But ({len(outputs)}) is required by the outputs."
                    )
                
            # validate outputs
            if outputs == [] or outputs == None:
                raise ValueError(f"[Event.on key=`{key}`] The outputs should not be empty.")
            if isinstance(outputs, tuple):
                outputs = list(outputs)
            if not isinstance(outputs, list):
                outputs = [outputs]

            
                
            # get event
            event = self._events.setdefault(key, GREvent())

            # validate fn parameters
            hints = get_type_hints(fn)
            params = [ hints[p] for p in inspect.signature(fn).parameters ]
            if event.params is None:
                event.params = params
            else:
                self._validate_params_type(params, event.params, key, fn)
            
            # add the event to the manager
            event.fns.append(fn)
            event.outputs.extend(outputs)

        return fn, outputs

    def trigger(
        self,
        keys: list[Event],
        *args
    ) -> list[any]:

        if not isinstance(keys, list):
            raise ValueError(f"[Event.trigger] The `keys` should be a list of event names.")
        
        output_vals = []
        for key in keys:
            if key not in self._events:
                raise ValueError(f"[Event.trigger key={key}] This event has no listeners.")

            # validate
            event = self._events[key]
            params = [ type(p) for p in args ]
            self._validate_params_type(params, event.params, key)

            # call all functions and merge the outputs
            for fn in event.fns:
                outs = fn(*args)
                if not isinstance(outs, tuple):
                    output_vals.append(outs)
                else:
                    output_vals.extend(outs)

        return output_vals
    
    def trigger_outputs(
        self,
        keys: list[Event],
    ):
        if not isinstance(keys, list):
            raise ValueError(f"[Event.trigger_outputs] The `keys` should be a list of event names.")
        
        called = set()
        output_comps = []
        for key in keys:
            if key not in self._events:
                raise ValueError(f"[Event.trigger_outputs key={key}] This event has no listeners and no outputs.")

            output_comps.extend(self._events[key].outputs)
            
        return output_comps

    def skip_trigger(
        self,
        keys: list[Event],
    ):
        return [ gr.skip() for _ in self.trigger_outputs(keys) ]
    
    # endregion Event Managing

    # region Statics

    @staticmethod
    def _validate_params_type(
        params: list, 
        params_base: list, 
        key: Event,
        fn: Callable = None, 
    ):
        if len(params) != len(params_base):
            if fn != None:
                raise ValueError(f"[Event.on key={key}] The given function `{fn}` takes ({len(params)}) parameters, but ({len(params_base)}) required!")
            else:
                raise ValueError(f"[Event.trigger key={key}] Triggering with {len(params)} parameters, but {len(params_base)} required!")

        for p, op in zip(params, params_base):
            if p != op:
                if fn != None:
                    raise ValueError(f"[Event.on key={key}] The given function `{fn}` has parameters: ({params}); but requires ({params_base})")
                else:
                    raise ValueError(f"[Event.trigger key={key}] Triggering with parameter types: ({params}); but requires ({params_base})")

    @staticmethod
    def _count_return_slots(func):
        src = textwrap.dedent(inspect.getsource(func))
        tree = ast.parse(src)
        counts = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Return):
                if node.value is None:
                    counts.add(0)
                elif isinstance(node.value, ast.Tuple) or isinstance(node.value, ast.List):
                    counts.add(len(node.value.elts))
                else:
                    counts.add(1)

        if len(counts) > 1:
            return -1
        elif len(counts) == 0:
            return 0

        return counts.pop()
    
    # endregion Statics
