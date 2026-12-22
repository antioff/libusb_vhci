# libusb_vhci: gear-репозиторий библиотеки для модуля ядра usb-vhci (ALT Linux p11, AltLinux)

Библиотека, через которую программа изображает USB-устройство на
виртуальном USB-контроллере (модуль ядра `usb-vhci-iocifc`). Нужна
эмулятору ключей HASP `usbhasp-vhci` (ветка `vhci_version` репозитория
`usbhasp`; основному пакету `usbhasp` она не нужна).

Связанные репозитории рядом:

| Репозиторий | Что даёт |
|---|---|
| `usb-vhci` | форк gear ALT: `kernel-source-usb-vhci` (исходники модуля) и готовые модули `kernel-modules-usb-vhci-6.12`, `kernel-modules-usb-vhci-6.18` |
| `libusb_vhci` (этот) | `libusb_vhci`, `libusb_vhci-devel` |
| `usbhasp` | эмулятор ключей HASP; всё перечисленное использует `usbhasp-vhci` из ветки `vhci_version` |

## Что внутри

| Путь | Что это |
|---|---|
| `libusb_vhci/` | исходники upstream как есть (github.com/voregnev/libusb_vhci, коммит в spec: `gitcommit`) |
| `patches/` | наши патчи (Patch0 и далее в spec) |
| `libusb_vhci.spec` | spec пакета, подробности в комментариях |
| `.gear/rules` | как gear собирает исходники для rpm |
| `update-sources.sh` | обновление `libusb_vhci/` из upstream, версия и changelog в spec (`-c`: коммит, тег, сборка) |

### Патчи

- `libusb_vhci-errno-param.patch`: у функций `usb_vhci_from_errno` и
  `usb_vhci_from_iso_packets_errno` параметр назывался `errno`, а это макрос
  glibc. Параметр превращался в указатель на функцию, и любой вызов падал.
  Переименован в `err`.

## Версии

- `Version: 0.9`. В `configure.ac` upstream записано 0.8 (так было в
  исходном проекте SourceForge), но пакет с самого начала назывался 0.9 (0.8
  с исправлениями voregnev). 0.9 оставлено, чтобы пакет обновлялся поверх
  уже установленных 0.9-alt1 и 0.9-alt11.
- `Release: alt<N>`: новый коммит upstream или наша правка: N+1. Если
  upstream когда-нибудь объявит версию больше 0.9, Version берётся оттуда,
  Release снова alt1.
- Каждой выложенной сборке соответствует тег git `<Version>-<Release>`
  (`gear-create-tag`).

## Сборка и выкладка (одной командой)

```bash
~/aflinux/git/RPM/build-gear.sh libusb_vhci
```

Скрипт собирает закоммиченное состояние в hasher `~/hasher_p11`, кладёт rpm
в `~/aflinux/repo/x86_64/RPMS.aflinux`, src.rpm в
`~/aflinux/repo/srpm` (прежние версии удаляет), пересобирает индексы
и пушит ветки и теги на GitHub. Пробная сборка незакоммиченных правок:
`COMMIT=1 build-gear.sh libusb_vhci`.

То же вручную:

```bash
cd ~/aflinux/git/RPM/libusb_vhci
gear --hasher -- hsh --apt-config=$HOME/apt/apt.conf.p11.x86_64 --no-sisyphus-check ~/hasher_p11
cp ~/hasher_p11/repo/x86_64/RPMS.hasher/libusb_vhci-*0.9-alt*.rpm ~/aflinux/repo/x86_64/RPMS.aflinux/
cp ~/hasher_p11/repo/SRPMS.hasher/libusb_vhci-*.src.rpm ~/aflinux/repo/srpm/
genbasedir --bloat --topdir=$HOME/aflinux/repo x86_64 aflinux
```

hasher один на все сборки (`~/hasher_p11`): если идёт другая сборка,
`hsh` ждёт её окончания.

## Обновление пакета

### A. Новый коммит upstream (скриптом)

```bash
cd ~/aflinux/git/RPM/libusb_vhci
./update-sources.sh      # проверить и обновить libusb_vhci/ и spec
./update-sources.sh -c   # то же + gear-commit, gear-create-tag, сборка и выкладка
```

Скрипт берёт последний коммит ветки `main` upstream; если он уже в spec:
`already up to date`. Иначе заменяет `libusb_vhci/`, проверяет, что патчи
из `patches/` ложатся (не ложатся: `WARNING`, ничего не меняет), ставит
`gitcommit`, Release, пишет changelog.

### A'. То же вручную

1. Скачать upstream и заменить каталог:
   ```bash
   cd ~/aflinux/git/RPM/libusb_vhci
   T=$(mktemp -d); git clone https://github.com/voregnev/libusb_vhci $T/up
   git -C $T/up log -1 --format=%H          # новый коммит
   rm -rf $T/up/.git $T/up/.vscode
   git rm -rq libusb_vhci && cp -a $T/up libusb_vhci && rm -rf $T
   ```
2. Проверить патчи: `patch -p1 --dry-run -d libusb_vhci < patches/<патч>`.
   Если upstream уже исправил то же самое, убрать патч из `patches/` и
   строки `Patch`/`%patch` из spec.
3. В spec: `gitcommit`, `Release` (+1), запись в changelog:
   `add_changelog -e "- upstream voregnev <коммит>" libusb_vhci.spec`.
4. `git add -A && gear-commit && gear-create-tag`
5. `~/aflinux/git/RPM/build-gear.sh libusb_vhci`
6. Пересобрать `usbhasp-vhci` (ветка `vhci_version` репозитория `usbhasp`), если поменялся `libusb_vhci.h` (ABI).

### B. Правка только нашей части (spec, патчи)

1. Поправить, `Release` +1, `add_changelog -e "- что сделано" libusb_vhci.spec`.
2. `git add -A && gear-commit && gear-create-tag`
3. `~/aflinux/git/RPM/build-gear.sh libusb_vhci`

### C. Если тег поставлен ошибочно

```bash
git tag -d <Version>-<Release>
# поправить, git commit --amend (если коммит ещё не выкладывали)
gear-create-tag -f
```

## Важные места spec

- Первый килобайт spec только ASCII (английская шапка): rpmbuild ALT иначе
  отвечает «не похож на файл спецификации». Русские комментарии ниже шапки.
- В комментариях spec не писать знак процента: rpm раскрывает макросы и там.
- `linux/usb-vhci.h` (заголовок модуля ядра) берётся из самого upstream,
  `src/include/usb-vhci.h`; он совпадает с заголовком в `usb-vhci` 1.15.
  Если модуль ядра поменяет ioctl, заголовки надо сверить.

## Что встроено и почему

Ничего: библиотека зависит только от glibc и libstdc++. Прежняя сборка
ставила статическую `libusb_vhci.a`; по правилам ALT она убрана.

## Установка

От root: `apt-get update && apt-get install libusb_vhci` (обычно ставится
сама как зависимость `usbhasp-vhci`).

## Зеркало на GitHub

Репозиторий https://github.com/antioff/libusb_vhci (публичный: BSD-3-Clause),
remote `github`. Пуш идёт сам в конце каждой `build-gear.sh libusb_vhci`;
после коммита без сборки: `~/aflinux/git/RPM/push-github.sh libusb_vhci`.
