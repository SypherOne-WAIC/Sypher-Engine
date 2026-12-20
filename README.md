# Sypher Engine · 0.1.0

Десктопный MVP для Python 3.11+. Распакуйте ZIP в доступную для записи папку и откройте терминал в каталоге `sypher_engine`.

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
# Прямой запуск:
python main.py --project /path/to/MyGame
python -m unittest discover -s tests -v
```

На Linux нужен рабочий графический сеанс Qt (включая libGL и зависимости xcb). Нет аудиоустройства — звук пропускается с предупреждением. Открывайте только доверенные проекты: пользовательский Python выполняется в процессе с правами пользователя, включая просмотр полей Inspector. Перехват исключений не является песочницей.

## Первый запуск

New project → имя → 2D Demo → родительский каталог. 2D Empty содержит только Main Camera. В Window можно вернуть закрытые доки. Ctrl+S сохраняет сцену и настройки **вне Play**. Сохраните проект перед закрытием. Play копирует данные сцены в память, Pause останавливает, Step выполняет шаг 1/60, Stop восстанавливает исходную сцену, но не изменения файлов. В Game используйте A/D или стрелки, Space, E, R. `~` (клавиша обратной кавычки) — консоль. В Window → Console есть строка команд и traceback.

1. Слева PlayerController2D разгоняет игрока, проверяет землю лучом по Ground, прыгает импульсом. Блок Bounce использует материал, Pendulum — шарнир. Перепрыгните маятник или пройдите под ним.
2. Справа в Spawn Zone при входе срабатывает MechanicZone2D, E создаёт PickupOrb из Prefabs. Подбор обрабатывает GameManager2D на игроке.
3. Door Trigger вызывает PlayAnimation и PlaySound на Door; первый вызов задержан на 0.08 с.
4. Canvas привязывает счёт, подсказку и Restart к краям видового окна. Кнопка вызывает Restart через OnPressed.

## Редактор

GameObject → фигура, камера или UI. ЛКМ на объекте — текущий инструмент, пустое место или ПКМ — панорама, колесо — масштаб. Snap = 32 единицы. Выбирайте UI через Hierarchy; Parent в Inspector меняет родителя. Для физики добавьте BoxCollider2D и при необходимости Rigidbody2D. Задавайте ненулевые размеры, положительную массу и масштаб. Координаты Y вверх, rotation в градусах. Списки, векторы `[120, 40]`, `true`, `false` и словари — JSON, строки без кавычек. Слои Default=0, Ground=1, Player=2, Pickup=3, UI=4. Sorting: Background, Default, Foreground, UI. В Package Manager меняются матрица и пакеты следующего запуска. Не отключайте Physics в демо при активных скриптах.

Project → Import, затем выберите файл и Copy GUID. Вставьте ID в texture_guid, material_guid или clip_guid. Не теряйте .meta при перемещении. Prefab сохраняет выделенное поддерево, двойной клик создаёт копию. Двойной клик по сцене переключает сцену с сохранением текущей. Двойной клик по .physmat позволяет править JSON. Script создаёт файл в Scripts; Check проверяет синтаксис, Save + Attach привязывает к выделенному объекту. Для редактирования существующего используйте Save в Script Editor, затем перезапустите Play. Пример:

```python
from sypher_scripting.api import *
from sypher_scripting.behaviour import SypherBehaviour

class Spinner(SypherBehaviour):
    @serialize_field(120.)
    def speed(self):
        return 120.
    def Update(self):
        self.transform.local_rotation += self.speed * Time.delta_time
```

В Inspector → Add Component → AnimationPlayer; Window → Animation правит ключи `[секунда, число]` для local_rotation, local_position.x/y или local_scale.x/y и autoplay (имя клипа). Animator на том же объекте сопоставляет имена состояний и клипы. Пример перехода: `{"from":"Idle","to":"Run","param":"moving","value":true}`. Задайте оба состояния, заполняйте parameters из скрипта. Граф и таймлайн визуализируют изменения после Apply. Встроенные клипы хранятся в сцене.

Source Outputs — массив, пример `[{"event":"OnTriggerEnter","target":"Door","input":"PlayAnimation","value":"Open","delay":0.15}]`. Target — уникальное имя или GUID объекта. Поддерживаются ToggleActive, Destroy, SetColor, PlaySound, PlayAnimation и имя метода без аргументов. События Python получают другой GameObject в OnTriggerEnter2D, OnTriggerExit2D, OnCollisionEnter2D, OnCollisionExit2D. Консоль: `sv_gravity -980`, `host_timescale 0.5`, `r_drawcolliders 1`, `sv_airaccelerate 12`, `restart`, `sv_cheats 1`, `ent_create PickupOrb`, `noclip`, `god` (защищает от Destroy). Снятие галочки активности отключает видимость, обработчики кадра и маску столкновений.

## Экспорт

File → Build, выберите стартовую сцену и пустой путь назначения. В build/Имя создаётся бинарник PyInstaller для текущей ОС и каталог data — переносите вместе. Сборка синхронная. Без PyInstaller или при ненулевом коде выхода создаётся исходный runtime без Editor: на целевой машине нужен Python, `python -m pip install -r requirements.txt`, затем run_game.bat или ./run_game.sh. Для нестандартных импортов динамических скриптов могут понадобиться дополнительные зависимости и hidden imports. Сначала протестируйте на целевой платформе.

## Архитектура и границы MVP

sypher_core — ECS, дерево трансформаций, GUID, JSON и Source; sypher_physics — pymunk, матрица и запросы (box_cast дискретный); sypher_scripting — lifecycle и глобальный API одного активного мира; sypher_runtime — цикл, звук, анимация и генерация демо; sypher_ui — layout; sypher_hub и sypher_editor — Qt. Runtime использует только GameView из пакета редактора. В инспекторе Play меняются поля скриптов; состав физики собирается при запуске, меняйте формы и связи до Play. Пресеты Game задают пропорции, а не размер отдельного framebuffer. Анимация поддерживает числовой трек на клип; сложные параметры редактируются JSON, без визуального перетаскивания узлов. Физические и шарнирные объекты лучше держать корневыми. Нет изоляции от зависаний, undo и фоновой сборки.

## Перенос сцены из браузера

В веб-редакторе выберите **File → Export Python Project**, распакуйте архив отдельно от движка, затем HUB → Browse → `project.json`. Экспортируются текстуры, основные трансформации и компоненты, привязанные скрипты и Canvas. Это конвертация, а не точное воспроизведение браузерной физики: проверьте параметры коллайдеров, размеры UI и настройки камеры. Скрипты демо зависят от имён Main Camera и Score. Обратный перенос Python-проекта не поддерживается. Для восстановления браузерной версии используйте **Export Web Project** и **Import Web Project** (JSON). Web Play — отдельная демонстрация на Canvas без исполнения Python. Команды и API из этого руководства относятся к десктопной версии.

Для сборки на Debian установите системную библиотеку соответствующей версии Python (например, libpython3.11) и собирайте из виртуального окружения. Проверяйте запуск собранной игры отдельно: успешная упаковка PyInstaller не гарантирует наличие зависимостей пользовательских скриптов на другой системе.
