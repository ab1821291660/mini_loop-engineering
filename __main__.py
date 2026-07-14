"""Runnable demos: ``python -m loop_engineering_lab demo``.

Every demo runs on the deterministic MockLLM so it works with no API key. Pass
``--real`` to route through the OpenAI adapter instead (requires the SDK and an
API key).
"""
from __future__ import annotations
import argparse
import os
import sys
# 允许直接以脚本方式运行(python __main__.py):
# 该项目使用相对导入,必须作为包运行。若不是通过包上下文启动(__package__ 为空),
# 就把父目录加入 sys.path 并设置 __package__,以便下面的相对导入正常工作。
#它在直接运行时,把父目录 D:\Github_romote 加入 sys.path,并把 __package__ 设为文件夹名,从而人为建立起包上下文,让后面的相对导入(以及子包间的 .. 导入)都能正常解析
if __package__ in (None, ""):
    _here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.dirname(_here))
    __package__ = os.path.basename(_here)




from .core.agent_loop import AgentLoop
from .core.control_stop import Budget, TerminationPolicy, scope_guard
from .core.state import LoopPhase
from .llm.base import LLMResponse, Message
from .llm.mock import MockLLM, call_tool, say
from .observability.tracing import Tracer
from .tools.base import ToolRegistry
from .tools.builtins import make_python_exec
from .verifiers.base import KeywordVerifier


def _react_policy(messages: list[Message]) -> LLMResponse:
    """A tiny scripted 'agent': run code once, read the result, then finish.

    This simulates the ReAct cycle (reason -> act -> observe -> reason) without
    a real model, so the demo is fully deterministic and offline.
    """
    last = messages[-1]
    if last.role == "tool":##工具执行的结果
        # We have observed the tool output -- now produce the verified answer.
        return say("The sum is 42. tests-pass", tokens=12)##===================================
    # First turn: decide to act.##大模型结果
    return call_tool("python_exec", code="print(sum(range(9)) + 6)")##===================================
def demo_react(real: bool = False) -> int:
    """A minimal verified ReAct loop end to end."""
    llm = MockLLM(policy=_react_policy)##===================================
    tools = ToolRegistry()
    tools.register(make_python_exec())


    verifier = KeywordVerifier("tests-pass")


    policy = TerminationPolicy(
        budget=Budget(max_iterations=6, max_tool_calls=4),##===================================
        success_when=lambda s: False,  # success is decided by the verifier
        stopping_rules=(scope_guard(allowed_paths=("src/",)),),##===================================
    )
    tracer = Tracer(echo=True)


    loop = AgentLoop(llm, tools, policy,    verifiers=[verifier], tracer=tracer)##===================================
    result = loop.run("Compute a number and confirm with a passing check.")##===================================
    print("\n=== RESULT ===")
    print(result.report())##===================================
    print("phase:", result.phase.value)
    print("final:", result.final_message)
    print("state:", result.state.__dict__)
    print("tracer:", result.tracer.__dict__)
    print(0 if result.phase is LoopPhase.SUCCEEDED    else 1)
    return 0 if result.phase is LoopPhase.SUCCEEDED    else 1


def demo_budget() -> int:
    """Show a loop that never finishes being stopped by its budget."""
    # The model always asks to run another tool; it never finishes.
    forever = MockLLM(policy=lambda msgs: call_tool("python_exec", code="pass"))
    tools = ToolRegistry()
    tools.register(make_python_exec())


    policy = TerminationPolicy(budget=Budget(max_iterations=3, max_tool_calls=3))


    loop = AgentLoop(forever, tools, policy,    tracer=Tracer())##===================================
    result = loop.run("Loop forever (the budget should stop me).")##===================================
    print("phase:", result.phase.value, "->", "budget enforced correctly" if result.phase is LoopPhase.FAILED
         else "BUDGET NOT ENFORCED")
    print(result.report())##===================================
    print("phase:", result.phase.value)
    print("final:", result.final_message)
    print("state:", result.state.__dict__)
    print("tracer:", result.tracer.__dict__)
    print(0 if result.phase is LoopPhase.FAILED    else 1)
    return 0 if result.phase is LoopPhase.FAILED else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="loop_engineering_lab")
    parser.add_argument("command", nargs="?", default="budget", choices=["demo", "budget"], help="which demo to run (default: demo)")##===================================
    parser.add_argument("--real", action="store_true", help="use a real LLM provider")##===================================
    args = parser.parse_args(argv)
    if args.command == "demo":
        return demo_react(real=args.real)##===================================
    if args.command == "budget":
        return demo_budget()##===================================
    return 2
if __name__ == "__main__":
    sys.exit(main())
# #D:\anaconda3\envs\58\python.exe D:\Github_romote\mini_loop-engineering\__main__.py
# {"iteration": 1, "kind": "model", "detail": {"wants_tool": true, "tokens": 24}, "at": 1784036646.348955}
# {"iteration": 1, "kind": "tool", "detail": {"name": "python_exec", "ok": true}, "at": 1784036646.348955}
##
# {"iteration": 2, "kind": "model", "detail": {"wants_tool": false, "tokens": 24}, "at": 1784036646.348955}
# {"iteration": 2, "kind": "verify", "detail": {"name": "contains:tests-pass", "passed": true}, "at": 1784036646.348955}
# {"iteration": 2, "kind": "terminal", "detail": {"phase": "succeeded"}, "at": 1784036646.348955}
#
# === RESULT ===
# ----phase=succeeded ----final_message=The sum is 42. tests-pass   ----iterations=2 tokens=48 tools=1 ----events={'model': 2, 'tool': 1, 'verify': 1, 'terminal': 1}
# phase: succeeded
# final: The sum is 42. tests-pass
# state: {'goal': 'Compute a number and confirm with a passing check.', 'phase': <LoopPhase.SUCCEEDED: 'succeeded'>, 'iteration': 2, 'messages': [Message(role='system', content='You are an autonomous engineering agent operating inside a verification loop. Work toward the goal one step at a time. Call a tool when you need to act on the world; reply with a final answer only when the goal is demonstrably met.', tool_call_id=None), Message(role='user', content='Compute a number and confirm with a passing check.', tool_call_id=None), Message(role='tool', content='[OK] 42\n', tool_call_id='c1'), Message(role='assistant', content='The sum is 42. tests-pass', tool_call_id=None)], 'transitions': [Transition(iteration=1, from_phase=<LoopPhase.PLANNING: 'planning'>, to_phase=<LoopPhase.REASONING: 'reasoning'>, reason='request next action', at=1784036646.348955), Transition(iteration=1, from_phase=<LoopPhase.REASONING: 'reasoning'>, to_phase=<LoopPhase.ACTING: 'acting'>, reason='invoke python_exec', at=1784036646.348955), Transition(iteration=1, from_phase=<LoopPhase.ACTING: 'acting'>, to_phase=<LoopPhase.OBSERVING: 'observing'>, reason='observe python_exec', at=1784036646.348955), Transition(iteration=2, from_phase=<LoopPhase.OBSERVING: 'observing'>, to_phase=<LoopPhase.REASONING: 'reasoning'>, reason='request next action', at=1784036646.348955), Transition(iteration=2, from_phase=<LoopPhase.REASONING: 'reasoning'>, to_phase=<LoopPhase.VERIFYING: 'verifying'>, reason='run verifiers', at=1784036646.348955), Transition(iteration=2, from_phase=<LoopPhase.VERIFYING: 'verifying'>, to_phase=<LoopPhase.SUCCEEDED: 'succeeded'>, reason='verified final answer', at=1784036646.348955)], 'tokens_used': 48, 'tool_calls_made': 1, 'started_at': 1784036646.348955, 'scratchpad': {'consecutive_no_progress': 0}}
# tracer: {'events': [TraceEvent(iteration=1, kind='model', detail={'wants_tool': True, 'tokens': 24}, at=1784036646.348955), TraceEvent(iteration=1, kind='tool', detail={'name': 'python_exec', 'ok': True}, at=1784036646.348955), TraceEvent(iteration=2, kind='model', detail={'wants_tool': False, 'tokens': 24}, at=1784036646.348955), TraceEvent(iteration=2, kind='verify', detail={'name': 'contains:tests-pass', 'passed': True}, at=1784036646.348955), TraceEvent(iteration=2, kind='terminal', detail={'phase': 'succeeded'}, at=1784036646.348955)], '_stream': <_io.TextIOWrapper name='<stdout>' mode='w' encoding='utf-8'>, '_echo': True}
# 0



# "The sum is 42. tests-pass"
            ##debug：：
            #D:\anaconda3\envs\58\python.exe D:\Github_romote\mini_loop-engineering\__main__.py
            # ----phase=failed ----final_message=[OK] (no output)   ----iterations=3 tokens=72 tools=3 ----events={'model': 3, 'tool': 3, 'terminal': 1}
            # phase: failed -> budget enforced correctly


