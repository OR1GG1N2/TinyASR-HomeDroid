# TinyASR HomeDroid

Локальное распознавание команд Assist на HomeDroid с Alpine ARM64. Экспериментальная версия. Русский, украинский и английский. Выбор языка задаётся профилем Assist.

## Установка без терминала

Дождитесь релиза с homedroid_tinyasr.zip. Откройте Настройки → Marketplace → Добавить по ссылке. Вставьте https://github.com/OR1GG1N2/TinyASR-HomeDroid и установите интеграцию. Перезапустите Home Assistant. В разделе Устройства и службы добавьте TinyASR HomeDroid. Выберите его в настройках голосового ассистента в поле Речь в текст.

В релиз входят модель и статический исполняемый файл. Исходный ZIP GitHub для установки не подходит. При настройке проверяются контрольные суммы, разрешение запуска и обработка тишины. Проверьте реальную команду в отладке Assist. При ошибке проверьте журнал Home Assistant и архитектуру Alpine. Исполнение из каталога конфигурации должно быть разрешено.

Моно PCM16 16 кГц, до 60 секунд. Распознавание после конца фразы. Модель загружается заново для каждой команды. Интеграция не отправляет аудио в сеть. Для удаления сначала выберите другой движок, затем удалите запись и пакет в Marketplace.

## Sources and license

GPL-3.0-or-later https://www.gnu.org/licenses/gpl-3.0.html
Engine source https://crates.io/crates/tinyasr/0.1.0 and https://github.com/dkaraush/tinyasr
Model and training sources https://huggingface.co/TelegramMessenger/TinyASR
Silero VAD (MIT) https://github.com/snakers4/silero-vad
Build instructions and exact build steps in .github/workflows/release.yml. Only public upstream weights and source files are used.

### 0.2.1

Файлы движка хранятся отдельно в .homedroid_tinyasr в папке конфигурации. Если и пакет, и кеш неполны, интеграция загружает исходный релиз v0.2.0 с GitHub и проверяет SHA-256 до распаковки. При полном удалении можно также удалить этот кеш. Для обновления перезапустите Home Assistant. Повторно добавлять настроенную интеграцию не нужно.
