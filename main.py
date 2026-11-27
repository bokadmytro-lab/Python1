import json
import os
import uuid
import FreeSimpleGUI as sg

# Файл, у якому зберігаються завдання
DATA_FILE = "tasks.json"


def load_tasks():
    """Завантажує завдання з JSON-файлу."""
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            # Перевіряємо структуру завантажених даних
            tasks = []
            for item in data:
                if isinstance(item, dict) and "title" in item:
                    tasks.append({
                        "id": item.get("id", str(uuid.uuid4())),
                        "title": str(item["title"]),
                        "completed": bool(item.get("completed", False))
                    })
            return tasks
        return []
    except (json.JSONDecodeError, OSError):
        sg.popup_error(
            "Не вдалося прочитати tasks.json.\n"
            "Програма продовжить роботу з порожнім списком."
        )
        return []


def save_tasks(tasks):
    """Зберігає поточний список завдань у JSON-файл."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(tasks, file, ensure_ascii=False, indent=4)
    except OSError:
        sg.popup_error("Не вдалося зберегти завдання у файл tasks.json.")


def make_list_values(tasks):
    """Готує текст для відображення завдань у Listbox."""
    values = []
    for number, task in enumerate(tasks, start=1):
        status = "[✓]" if task["completed"] else "[ ]"
        values.append(f"{number}. {status} {task['title']}")
    return values


def get_selected_index(values, tasks):
    """Повертає індекс вибраного завдання або None."""
    if not values:
        return None

    selected = values[0]
    try:
        return int(selected.split(".", 1)[0]) - 1
    except (ValueError, IndexError):
        return None


def main():
    sg.theme("LightBlue3")

    tasks = load_tasks()

    layout = [
        [sg.Text("TaskHub — менеджер завдань", font=("Arial", 18, "bold"))],
        [sg.Text("Введіть назву завдання:")],
        [
            sg.Input(key="-TASK-", expand_x=True, focus=True),
            sg.Button("Додати", key="-ADD-")
        ],
        [sg.Text("Список завдань:")],
        [
            sg.Listbox(
                values=make_list_values(tasks),
                size=(55, 12),
                key="-LIST-",
                select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
                enable_events=True,
                expand_x=True,
                expand_y=True
            )
        ],
        [
            sg.Button("Позначити виконаним", key="-DONE-"),
            sg.Button("Редагувати", key="-EDIT-"),
            sg.Button("Видалити", key="-DELETE-")
        ],
        [
            sg.Button("Очистити поле", key="-CLEAR-"),
            sg.Button("Вийти", key="-EXIT-")
        ],
        [sg.Text("Зміни автоматично зберігаються у файлі tasks.json.",
                 text_color="gray", font=("Arial", 9))]
    ]

    window = sg.Window(
        "TaskHub",
        layout,
        size=(650, 480),
        resizable=True,
        finalize=True
    )

    while True:
        event, values = window.read()

        if event in (sg.WIN_CLOSED, "-EXIT-"):
            break

        if event == "-ADD-":
            title = values["-TASK-"].strip()

            if not title:
                sg.popup_warning("Введіть текст завдання.")
                continue

            tasks.append({
                "id": str(uuid.uuid4()),
                "title": title,
                "completed": False
            })
            save_tasks(tasks)
            window["-LIST-"].update(values=make_list_values(tasks))
            window["-TASK-"].update("")

        elif event == "-DONE-":
            index = get_selected_index(values["-LIST-"], tasks)

            if index is None or index < 0 or index >= len(tasks):
                sg.popup_warning("Спочатку виберіть завдання зі списку.")
                continue

            tasks[index]["completed"] = not tasks[index]["completed"]
            save_tasks(tasks)
            window["-LIST-"].update(values=make_list_values(tasks))

        elif event == "-EDIT-":
            index = get_selected_index(values["-LIST-"], tasks)

            if index is None or index < 0 or index >= len(tasks):
                sg.popup_warning("Виберіть завдання, яке потрібно редагувати.")
                continue

            new_title = values["-TASK-"].strip()

            if not new_title:
                sg.popup_warning(
                    "Введіть новий текст завдання у поле над списком."
                )
                continue

            tasks[index]["title"] = new_title
            save_tasks(tasks)
            window["-LIST-"].update(values=make_list_values(tasks))
            window["-TASK-"].update("")

        elif event == "-DELETE-":
            index = get_selected_index(values["-LIST-"], tasks)

            if index is None or index < 0 or index >= len(tasks):
                sg.popup_warning("Виберіть завдання, яке потрібно видалити.")
                continue

            answer = sg.popup_yes_no(
                f"Видалити завдання «{tasks[index]['title']}»?"
            )
            if answer == "Yes":
                tasks.pop(index)
                save_tasks(tasks)
                window["-LIST-"].update(values=make_list_values(tasks))

        elif event == "-CLEAR-":
            window["-TASK-"].update("")

    save_tasks(tasks)
    window.close()


if __name__ == "__main__":
    main()
