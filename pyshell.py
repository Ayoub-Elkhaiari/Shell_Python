#!/usr/bin/env python3
import sys
import state, parser, executor, completion, gui
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        gui.start_gui()
        return

    completion.setup_completion()
    while True:
        try:
            line = input(state.PROMPT)
        except EOFError:
            print()
            break
        except KeyboardInterrupt:
            print()
            continue

        if not line.strip():
            continue

        state.history.append(line)
        segments = parser.parse_command(line)
        if not segments:
            continue

        try:
            executor.run_pipeline(segments)
        except Exception as e:
            print("Error executing command:", e)

if __name__ == "__main__":
    main()
