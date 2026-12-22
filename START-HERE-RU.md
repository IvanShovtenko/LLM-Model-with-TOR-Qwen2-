# Быстрый старт — Windows, Linux и macOS

## 1. Установка одной командой

### Windows 10/11 — PowerShell

```powershell
irm https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.ps1 | iex
```

### Linux — bash

```bash
curl -fsSL https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.sh | bash
```

### macOS — Terminal

```bash
curl -fsSL https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.sh | bash
```

Установщик скачает исходники проекта из последнего GitHub Release. Пока релизов нет — использует ветку `main`. Затем он установит `uv`, управляемый Python 3.12, зависимости Python, Tor Browser и подходящий geckodriver. Создаст конфигурацию и зарегистрирует команду `tor-mcp`.

Установку можно запустить и из локального клона репозитория: `install.ps1` на Windows или `./install.sh` на Linux/macOS.

## 2. Ollama и модель

Если Ollama не установлен, установщик предложит его установить. Для новой установки рекомендуемая модель выбирается по умолчанию:

`Qwen2.5-Coder-3B-Instruct-abliterated-Q5_K_M`

Она будет скачана с Hugging Face, проверена по SHA-256 и импортирована в Ollama под именем:

`tor-mcp-qwen2.5-coder:3b-q5`

Можно оставить уже установленную модель Ollama, выбрать другую установленную модель либо указать тег из Ollama Library. Для агента не требуется специальная поддержка tool calling: MCP-инструменты вызывает сам код агента, а модель используется для планирования запросов и подготовки ответов.

Модельный репозиторий указывает лицензию `qwen-research`. Перед использованием ознакомься с условиями на [странице модели](https://huggingface.co/bartowski/Qwen2.5-Coder-3B-Instruct-abliterated-GGUF).

## 3. Запуск

После установки открой новое окно терминала и выполни:

```text
tor-mcp
```

Если команда не распознаётся, открой новый терминал, чтобы он перечитал переменную `PATH`.

Команды агента:

| Ввод | Действие |
|---|---|
| `любой вопрос` | Поиск по `.onion` по умолчанию |
| `/web вопрос` | Поиск в обычном интернете через Tor |
| `/onion вопрос` | Явный поиск по `.onion` |
| `https://...` или `.onion` URL | Прочитать указанную страницу |
| `help` | Показать команды |
| `exit` | Выйти |

## 4. Обслуживание

```text
tor-mcp --doctor      # проверить установку
tor-mcp --repair      # восстановить зависимости и настройки
tor-mcp --update      # обновить проект и повторно проверить установку
tor-mcp --version     # показать версию
tor-mcp --uninstall  # удалить Tor-Browser-MCP
```

При удалении Ollama и её общая база моделей остаются нетронутыми. Если проект установлен из Git-клона, `--uninstall` удаляет локальное окружение и сгенерированные файлы, но сохраняет исходники Git.

## 5. MCP-клиент

В конце установки будет выведен JSON-фрагмент `mcpServers`. Добавь его в конфигурацию своего MCP-клиента. В нём будут реальные пути текущего компьютера.

## 6. Важные локальные файлы

`.venv/`, `components/`, `tor_data/`, `config.toml`, `.downloads/`, локальные модели и `.onion-session.json` не входят в GitHub-репозиторий. Не добавляй их в коммиты.

Tor не гарантирует полную анонимность. Не вводи пароли и личные данные на недоверенных сайтах; содержимое страниц и поисковые результаты следует считать непроверенными.
