from pathlib import Path

import pyautogui


def main():
    command = Path(__file__).with_name("command.txt").read_text(encoding="utf-8").rstrip("\r\n")
    pyautogui.write(command)
    pyautogui.press("enter")


if __name__ == "__main__":
    main()
