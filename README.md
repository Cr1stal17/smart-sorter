<img src="icon.png" width="96" align="right" alt="">

# SmartSorter: Умный сортировщик файлов

Раскладывает файлы из папки (например, «Загрузки») по подпапкам: по типу (Изображения, Документы, Видео…), по дате (Год/Месяц) или по типу и дате сразу.

![SmartSorter](docs/screenshot.png)

## Что умеет

- Предпросмотр: можно заранее посмотреть, куда попадёт каждый файл
- Отмена последней сортировки одной кнопкой
- Для фотографий берётся дата съёмки из EXIF
- Существующие файлы не перезаписываются, к имени добавляется (1), (2)…
- Можно включить подпапки и указать отдельную папку назначения
- Имена папок создаются на выбранном языке интерфейса

## Возможности интерфейса

- 6 языков: English, Русский, Українська, Deutsch, Español, Français. По умолчанию выбирается язык системы, сменить его можно в меню слева.
- Светлая, тёмная или системная тема.
- История всех операций хранится в локальной базе SQLite.
- Работает на Windows, macOS и Linux.

## Установка

### Вариант 1. Готовая программа

Скачайте архив для своей системы на странице **Releases** этого репозитория, распакуйте его и запустите `SmartSorter`.

> Windows может показать предупреждение SmartScreen, потому что программа не подписана. Нажмите «Подробнее», затем «Выполнить в любом случае».
> На macOS при первом запуске нажмите на программу правой кнопкой мыши и выберите «Открыть».

### Вариант 2. Из исходников (Python 3.10+)

```bash
git clone https://github.com/Cr1stal17/smart-sorter.git
cd smart-sorter
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py              # окно программы
python app.py --lang en    # сразу на нужном языке
```

> На Linux для окна может понадобиться Tk: `sudo apt install python3-tk`.

## Командная строка

Всё то же самое доступно без окна, например для запуска по расписанию:

```bash
python sorter.py ~/Downloads                       # по типам
python sorter.py ~/Downloads --mode date           # Год/Месяц
python sorter.py ~/Downloads --mode type_date --dry-run
python sorter.py ~/Downloads --recursive --dest ~/Sorted
python sorter.py ~/Downloads --undo
```

Справка: `python sorter.py -h`. Язык сообщений задаётся флагом `--lang ru|en|uk|de|es|fr`.

## Где хранятся данные

Настройки, история и последняя выбранная папка лежат в файле `data.db`:

| Система | Папка |
|---|---|
| Windows | `%APPDATA%\SmartSorter` |
| macOS | `~/Library/Application Support/SmartSorter` |
| Linux | `~/.local/share/smartsorter` |

Путь можно задать переменной окружения `SMARTSORTER_DATA`.

## Обновления

Программа сама, не чаще раза в день, проверяет на GitHub, не вышла ли новая версия. Если вышла, она покажет, что нового, и предложит обновиться:
- **Обновить сейчас**: загрузка, проверка целостности (SHA-256), замена и перезапуск. Настройки и данные сохраняются;
- **Позже**: спросит снова при следующей проверке;
- **Пропустить эту версию**: больше не напоминать о ней.

Проверить вручную или отключить автопроверку можно в «Настройках» → «Обновления». Работает и для готовой программы (EXE / .app), и для запуска из исходников (`python app.py`).

### Как выпустить новую версию

1. Внесите изменения и поменяйте номер в `app.py`: `APP_NAME, VERSION = "SmartSorter", "1.6.1"`.
2. Загрузите и поставьте метку версии:
   ```bash
   git commit -am "Что изменилось"
   git push
   git tag v1.6.1 && git push origin v1.6.1
   ```
3. GitHub Actions прогонит тесты, соберёт программу для Windows, macOS и Linux и опубликует выпуск (вкладка **Releases**). Установленные программы сами предложат обновиться.

Метка должна совпадать с версией в `app.py`, иначе сборка остановится с понятной ошибкой.

## Автотесты

```bash
pip install -r requirements-dev.txt
pytest                # на Linux без экрана: xvfb-run -a pytest
```

Тесты проверяют логику программы, все 6 языков и открытие окна. GitHub запускает их сам на Windows, macOS и Linux после каждого пуша (вкладка **Actions**), и перед каждой сборкой EXE.

## Сборка EXE

```bash
pip install pyinstaller
python build.py          # dist/SmartSorter.exe (Windows), dist/SmartSorter.app (macOS), dist/SmartSorter (Linux)
python build.py --cli    # дополнительно консольная версия SmartSorter-cli
```

PyInstaller собирает программу только для той системы, на которой его запускают. Чтобы получить версии для всех трёх систем сразу, используйте GitHub Actions.

## Публикация на GitHub

```bash
git init
git add .
git commit -m "SmartSorter 1.6.0"
git branch -M main
git remote add origin https://github.com/Cr1stal17/smart-sorter.git
git push -u origin main
git tag v1.6.0 && git push origin v1.6.0   # запускает сборку и выпуск
```

После пуша тега GitHub Actions соберёт программу для Windows, macOS и Linux и приложит архивы к релизу. Ход сборки виден на вкладке **Actions**.

## Структура проекта

| Файл | Назначение |
|---|---|
| `app.py` | Окно программы (CustomTkinter) |
| `sorter.py` | Логика и версия для командной строки |
| `gui_common.py` | Общие элементы интерфейса: меню, журнал, история, настройки |
| `db.py` | Локальная база SQLite |
| `i18n.py`, `translations.py` | Языки интерфейса |
| `build.py` | Сборка EXE через PyInstaller |
| `tests/` | Автотесты (pytest) |
| `.github/workflows/tests.yml` | Запуск тестов на трёх системах |
| `.github/workflows/build.yml` | Автосборка для трёх систем |

---

## English

**SmartSorter**: sorts files into folders by type and/or date, with preview and undo.

Interface in 6 languages (EN, RU, UK, DE, ES, FR), light/dark theme, SQLite history, Windows/macOS/Linux.

```bash
pip install -r requirements.txt
python app.py            # GUI
python sorter.py -h       # command line
python build.py          # single-file executable via PyInstaller
```
Push a tag like `v1.0.0` to let GitHub Actions build Windows, macOS and Linux versions and attach them to a release.
