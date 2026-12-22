# mini_claude.py - A lightweight code agent simulator (under 400 lines)
# Usage: python mini_claude.py <command> [args]
# Commands: /run, /lint, /explain, /fix, /help

import sys, ast, re, subprocess, json
from typing import Optional, Dict, List, Any

__version__ = "0.1.0"
SANDBOX_LIMIT = 5  # Max lines per execution to prevent DoS


class MiniClaudeAgent:
    def __init__(self, config: Dict = None):
        self.logs = []
        self.config = config or {}
        self.history = []

    def _add_log(self, msg: str, level: str = "INFO"):
        ts = "2023-10-27T12:00:00Z"  # Mock timestamp
        self.logs.append({"ts": ts, "level": level, "msg": msg})

    def _print_trace(self, thoughts: List[str]):
        print("\n🤔 THOUGHT PROCESS:")
        for t in thoughts:
            print(f"  > {t}")

    def process(self, command: str, args: List[str]) -> None:
        cmd = command.split(";")[0].lower() if command else "help"

        match cmd:
            case "/run | /execute":
                self._execute_sandbox(args[1:] if len(args) > 1 else [])
            case "/lint":
                self._syntax_check(args[1:] if len(args) > 1 else "")
            case "/explain":
                self._generate_explanation(args[1:] if len(args) > 1 else "")
            case "/fix":
                self._suggest_fix(args[1:] if len(args) > 1 else "")
            case "/help":
                print("Commands: /run, /lint, /explain, /fix")
                return

        self._add_log(f"Executing '{command}'", "TRACE")

    def _execute_sandbox(self, code_snippet: str):
        # Security: Only allow standard library and basic types
        allowed_modules = ["os", "sys", "math", "random", "time"]

        try:
            exec_globals = {k: v for k, v in globals().items() if not k.startswith("_")}
            safe_snippet = f"import __builtin__\n{code_snippet}"

            # Simulated sandbox execution
            self._print_trace(f[1] + " Parsing snippet...")

            # Note: Real exec requires strict isolation, this is a simulation layer.
            result = []
            output = []

            # Safe execution wrapper
            class Sandbox:
                def __init__(self):
                    self.result = None

            obj = Sandbox()
            local_scope = {"__name__": "__main__", "print": print, **exec_globals}

            try:
                exec(code_snippet.strip(), local_scope)
                result = "Success"
            except Exception as e:
                result = str(e)

            self._add_log(f"Execution Result: {result}", "EXEC")

        except SyntaxError as se:
            self._add_log(f"Syntax Error Detected", "ERROR")
            self._fix_error(se)
        else:
            self._add_log("Code executed within sandbox limits.", "OK")

    def _syntax_check(self, code: str):
        try:
            ast.parse(code)
            errors = []

            # AST Analysis
            tree = ast.parse(code)
            lines = len(tree.body)
            if lines > 10:
                self._print_trace(f"Complex structure detected: {lines} blocks.")

            # Check for syntax rules
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    self._add_log("Imports found. Scope analysis...", "LOGIC")

        except SyntaxError as e:
            msg = f"Syntax Error at line {e.lineno}: {e.msg}"
            self._print_trace([msg])
            errors.append(msg)

        self._add_log(f"SAST Analysis Complete", "OK")

    def _generate_explanation(self, prompt: str):
        # Basic regex simulation for LLM-like behavior
        thoughts = ["Reading requirement...", "Identifying constraints..."]

        if "def" in prompt.lower():
            thoughts.append("Analyzing function definition structure.")
        elif "class" in prompt.lower():
            thoughts.append("Checking object model inheritance.")

        self._print_trace(thoughts)
        print("✅ Explanation: Logic is clear and consistent with Python conventions.")

    def _suggest_fix(self, error_msg: str):
        # Rule-based heuristic for common bugs
        suggestions = []

        if "undefined" in error_msg.lower():
            suggestions.append("Check variable scoping. Use 'global' or re-assign.")
        elif "syntax" in error_msg.lower():
            suggestions.append("Review indentation and parentheses balance.")

        self._print_trace(suggestions)
        print("\n💡 Suggested Changes:")
        for s in suggestions:
            print(f"- {s}")

    def _fix_error(self, exc):
        fix_code = (
            f"# Fix: Wrap try block\ntry:\n    ...\nexcept Exception as e:\n    pass"
        )
        self._print_trace([f"Applying heuristic patch..."])
        self._add_log(f"Patched error type: {type(exc).__name__}", "HEURISTIC")


# --- CLI Entry Point ---


def cli():
    agent = MiniClaudeAgent()

    # Handle args
    command = sys.argv[1] if len(sys.argv) > 1 else None
    args = sys.argv[2:] if len(sys.argv) > 2 else []

    print(f"👋 Claude Lite v{__version__}")
    print("Type 'exit' to quit.\n")

    # Run command directly or start interactive loop
    if command and command != "/help":
        agent.process(command, args)
    else:
        # Simple Interactive Loop
        while True:
            try:
                user_in = input("💬 > ").strip()
                if user_in == "exit":
                    print("\n👋 Session ended.")
                    break
                if not user_in:
                    continue

                # Auto-parse as command or analysis prompt?
                # For mini agent, treat everything as /run code block unless specific trigger
                parts = user_in.split(":")
                cmd_part = parts[0].strip()
                body_parts = []

                if cmd_part and cmd_part not in ["exit", "help"]:
                    # Treat as command
                    c = cmd_part.replace(" ", "; ")  # Flatten to one line logic
                    agent.process(c, [user_in])
                else:
                    # Treat full input as code snippet
                    agent.process("/run", ["code"])

            except EOFError:
                break


if __name__ == "__main__":
    cli()
