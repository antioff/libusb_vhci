#!/bin/sh -eu
# Обновить исходники libusb_vhci из upstream (github.com/voregnev/libusb_vhci).
#
# Что делает:
#  1) узнаёт последний коммит ветки main upstream (git ls-remote);
#  2) если он совпадает с gitcommit в spec: сообщает и ничего не меняет;
#  3) иначе скачивает этот коммит, заменяет каталог libusb_vhci/ его
#     содержимым (без .git и .vscode), проверяет, что наши патчи из
#     patches/ ещё ложатся (patch --dry-run);
#  4) ставит в spec gitcommit, Release: alt<N+1> (Version 0.9 не трогает:
#     в configure.ac upstream записано 0.8, см. комментарий в spec; если
#     там стало больше 0.9, ставит Version из configure.ac и Release alt1),
#     добавляет запись в changelog;
#  5) с ключом -c: gear-commit, gear-create-tag и сборка с выкладкой
#     (~/claude-desktop/git/RPM/build-gear.sh).
#
# Запуск: ./update-sources.sh [-c]
COMMIT=0
[ "${1:-}" = "-c" ] && COMMIT=1
UP="${UP:-https://github.com/voregnev/libusb_vhci}"
# без окна запроса логина, если репозиторий upstream пропадёт
export GIT_TERMINAL_PROMPT=0 GIT_ASKPASS=/bin/false

G="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
SPEC="$G/libusb_vhci.spec"
cd "$G"
if [ "$COMMIT" = 1 ] && [ -n "$(git status --porcelain)" ]; then
	echo "uncommitted changes in $G, commit them first" >&2
	exit 1
fi

NEW="$(git ls-remote "$UP" refs/heads/main | cut -f1)"
[ -n "$NEW" ] || { echo "cannot read $UP" >&2; exit 1; }
OLD="$(sed -n 's/^%define gitcommit //p' "$SPEC")"
echo "upstream main: $NEW, spec: $OLD"
if [ "$NEW" = "$OLD" ]; then
	echo "already up to date"
	exit 0
fi

T="$(mktemp -d "${TMPDIR:-/tmp}/libusb_vhci.XXXXXX")"
trap 'rm -rf "$T"' EXIT
git clone -q "$UP" "$T/up"
git -C "$T/up" checkout -q "$NEW"
rm -rf "$T/up/.git" "$T/up/.vscode"
# наши патчи должны ложиться на новый код
for p in patches/*.patch; do
	[ -e "$p" ] || continue
	patch -d "$T/up" -p1 --dry-run -s < "$p" >/dev/null ||
		{ echo "WARNING: $p does not apply to $NEW, fix it by hand" >&2; exit 1; }
done
git rm -rq libusb_vhci
cp -a "$T/up" libusb_vhci

# версия: 0.9 пока upstream не ушёл дальше 0.9
UPVER="$(sed -n 's/^AC_INIT(\[libusb_vhci\], \[\([^]]*\)\]).*/\1/p' libusb_vhci/configure.ac)"
CURVER="$(sed -n 's/^Version: //p' "$SPEC")"
if [ "$(printf '%s\n%s\n' "$UPVER" "$CURVER" | sort -V | tail -1)" != "$CURVER" ]; then
	sed -i "s/^Version: .*/Version: $UPVER/; s/^Release: .*/Release: alt1/" "$SPEC"
else
	N="$(sed -n 's/^Release: alt\([0-9]*\)$/\1/p' "$SPEC")"
	sed -i "s/^Release: .*/Release: alt$((N + 1))/" "$SPEC"
fi
sed -i "s/^%define gitcommit .*/%define gitcommit $NEW/" "$SPEC"
add_changelog -e "- upstream voregnev $(echo "$NEW" | cut -c1-7)" "$SPEC"
echo "updated to $NEW"

if [ "$COMMIT" = 1 ]; then
	git add -A
	gear-commit --no-edit
	gear-create-tag
	"$G/../build-gear.sh" libusb_vhci
else
	echo "next: git add -A && gear-commit && gear-create-tag && ../build-gear.sh libusb_vhci"
fi
