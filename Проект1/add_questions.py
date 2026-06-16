import json


def edit_questions():
    try:
        with open('questions.json', 'r', encoding='utf-8') as f:
            questions = json.load(f)
    except FileNotFoundError:
        questions = []

    while True:
        print("\nТекущие вопросы:")
        for i, q in enumerate(questions, 1):
            print(f"{i}. {q['text'][:50]}...")

        print("\n1. Добавить вопрос")
        print("2. Редактировать вопрос")
        print("3. Удалить вопрос")
        print("4. Сохранить и выйти")
        choice = input("Выберите действие: ")

        if choice == "1":
            text = input("Текст вопроса: ")
            options = []
            for i in range(4):
                options.append(input(f"Вариант {i + 1}: "))
            correct = int(input("Номер правильного ответа (1-4): ")) - 1
            questions.append({
                "text": text,
                "options": options,
                "correct": correct
            })
        elif choice == "2":
            # Реализация редактирования
            pass
        elif choice == "3":
            # Реализация удаления
            pass
        elif choice == "4":
            with open('questions.json', 'w', encoding='utf-8') as f:
                json.dump(questions, f, ensure_ascii=False, indent=2)
            break


if __name__ == "__main__":
    edit_questions()