"""Sandbox bulky tool output; retrieve with FTS search (context-mode pattern, eval-first)."""

from context_sandbox.metrics import byte_reduction_ratio, estimate_tokens
from context_sandbox.sandbox import ContextPacket, ToolSandbox

__all__ = [
    "ContextPacket",
    "ToolSandbox",
    "byte_reduction_ratio",
    "estimate_tokens",
]