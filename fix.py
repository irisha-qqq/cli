from pathlib import Path

FILE = Path("app.pyw")
text = FILE.read_text(encoding="utf-8")
Path("app_backup.pyw").write_text(text, encoding="utf-8")  # копия на всякий случай

fixed = []
count = 0
for line in text.splitlines():
    if "[]" in line and "," in line and ("self._bulbs" in line or "self._snow" in line):
        indent = " " * (len(line) - len(line.lstrip()))
        fixed.append(indent + "self._snow = []")
        fixed.append(indent + "self._snow_items = []")
        fixed.append(indent + "self._bulbs = []")
        fixed.append(indent + "self._burst = []")
        fixed.append(indent + "self._stars = []")
        count += 1
    else:
        fixed.append(line)

new = "\n".join(fixed) + "\n"
FILE.write_text(new, encoding="utf-8")
print("Исправлено строк:", count)

try:
    compile(new, "app.pyw", "exec")
    print("ВСЁ В ПОРЯДКЕ. Запускай: python app.pyw")
except SyntaxError as e:
    print("Осталась ошибка в строке", e.lineno, ":", e.msg)
    lines = new.splitlines()
    if e.lineno and e.lineno <= len(lines):
        print("Текст строки:", lines[e.lineno - 1])