import re

BOT_KNOWLEDGE_BASE: dict[str, str] = {
    "python": (
        "Python — это высокоуровневый интерпретируемый язык программирования с лаконичным "
        "синтаксисом и динамической типизацией. Он широко применяется в веб-разработке "
        "(FastAPI, Django), анализе данных, машинном обучении и автоматизации."
    ),
    "java": (
        "Java — это объектно-ориентированный язык программирования со строгой статической "
        "типизацией, работающий на виртуальной машине JVM по принципу «написано однажды — "
        "работает везде». Используется в крупных корпоративных системах и Android-разработке."
    ),
    "c++": (
        "C++ — это компилируемый язык программирования общего назначения с поддержкой "
        "низкоуровневой работы с памятью и ООП. Применяется для создания игровых движков, "
        "операционных систем, драйверов и высоконагруженных сервисов."
    ),
    "rust": (
        "Rust — это современный системный язык программирования, обеспечивающий высокую "
        "производительность и безопасность памяти без сборщика мусора благодаря системе "
        "владения (ownership) и заимствования (borrowing)."
    ),
}

DEFAULT_BOT_REPLY = (
    "Извини, я учебный бот и пока отвечаю только на вопросы о языках программирования: "
    "Python, Java, C++ и Rust. Попробуй спросить, например: «Что такое Python?»."
)


def generate_bot_reply(user_text: str) -> str:
    normalized = user_text.lower()

    if "c++" in normalized or "си++" in normalized or "cpp" in normalized:
        return BOT_KNOWLEDGE_BASE["c++"]

    if re.search(r"\bpython\b|питон", normalized):
        return BOT_KNOWLEDGE_BASE["python"]

    if re.search(r"\bjava\b|джава", normalized):
        return BOT_KNOWLEDGE_BASE["java"]

    if re.search(r"\brust\b|раст", normalized):
        return BOT_KNOWLEDGE_BASE["rust"]

    return DEFAULT_BOT_REPLY
