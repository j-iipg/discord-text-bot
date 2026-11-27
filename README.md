# Discord Text Bot (User-Install App)

Бот для отправки сохранённых текстов командами `/text` и `/say` в любом чате Discord, плюс автоотправка по таймеру на серверах, куда бот добавлен.

## Быстрый старт (Windows)

1. Установи [Python 3.10+](https://python.org) (галочка **Add to PATH**).
2. Скачай репозиторий: **Code → Download ZIP** или `git clone`.
3. Запусти `start.bat` — он создаст `config.json`.
4. Впиши в `config.json` токен бота и свой `owner_id`, запусти `start.bat` снова.

## Настройка в Developer Portal

1. https://discord.com/developers/applications → **New Application**.
2. **Bot** → **Reset Token** → скопируй в `config.json`.
3. **Installation**:
   - Installation Contexts: ✅ User Install, ✅ Guild Install
   - Install Link: Discord Provided Link
   - User Install scopes: `applications.commands`
   - Guild Install scopes: `applications.commands`, `bot`; права: View Channels, Send Messages
4. Открой ссылку установки → **Добавить в мои приложения**.

## Команды

| Команда | Что делает |
|---|---|
| `/text пресет` | отправить сохранённый текст |
| `/say текст` | отправить любой текст (`\n` — новая строка) |
| `/preset add / remove / list` | управление текстами |
| `/auto on пресет часы` | автоотправка в текущий канал (по умолчанию раз в 3 ч.) |
| `/auto off` / `/auto list` | выключить / список |

## Ограничения Discord

- Автоотправка (`/auto`) работает только на серверах, куда бот добавлен (Guild Install).
- На чужих серверах нужно право «Использовать внешние приложения»; на больших серверах без бота ответ может быть виден только тебе.
- Бот работает, пока открыт `start.bat`.

> `config.json` с токеном в `.gitignore` — никогда не заливай его в репозиторий.
