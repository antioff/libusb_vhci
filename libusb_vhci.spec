# libusb_vhci.spec - userspace library for the usb-vhci kernel module,
# packaged for ALT Linux p11 (AltLinux).
#
# NOTE (ASCII header): rpmbuild in ALT checks the beginning of a spec file
# and refuses it ("does not appear to be a specfile") when it contains
# non-ASCII bytes. This English header is therefore kept longer than 1 KiB
# and all detailed comments in Russian follow below it. Do not shorten it
# and do not put Russian text above the line of dashes.
#
# Package summary: libusb_vhci is a C/C++ library that talks to the
# usb-vhci-iocifc kernel module (Virtual Host Controller Interface) and
# lets a userspace program emulate USB devices. It is used by usbhasp
# (USB HASP key emulator). Upstream: the original SourceForge project
# usb-vhci (libusb_vhci 0.8) plus fixes from github.com/voregnev, the
# exact upstream commit is in the gitcommit define below.
#
# Build: gear --hasher -- hsh ~/hasher_p11 (see README.md in this repo).
# Sources: directory libusb_vhci/ in git (tar rule in .gear/rules).
# Kernel module: packages kernel-source-usb-vhci and
# kernel-modules-usb-vhci-<flavour> from the gear repos usb-vhci and
# kernel-modules-usb-vhci next to this one.
#
# Maintainer notes and update procedure: README.md, section "Update".
# -------------------------------------------------------------------------
# Пакет libusb_vhci: библиотека для модуля ядра usb-vhci (виртуальный
# USB-контроллер), через неё программа в пространстве пользователя
# изображает USB-устройство. Нужна эмулятору ключей HASP usbhasp.
#
# Версия: в configure.ac upstream записано 0.8, но пакет с самого начала
# назывался 0.9 (0.8 + исправления voregnev); номер 0.9 оставлен, чтобы
# обновление шло поверх уже установленных 0.9-alt1 и 0.9-alt11.
# Каким коммитом upstream собран пакет: gitcommit ниже, его ставит
# ./update-sources.sh.
#
# Чем отличается от прежней сборки (0.9-alt11):
#  - заголовок linux/usb-vhci.h берётся из самого upstream
#    (src/include/usb-vhci.h), отдельный архив linux.tar.bz2 не нужен;
#  - статическая библиотека не собирается (правило ALT: без .a);
#  - libusb_vhci.so (ссылка для сборки) перенесена в devel, в основном
#    пакете только libusb_vhci.so.0*;
#  - исправлена usb_vhci_from_errno (Patch0, см. ниже);
#  - убраны сообщения в post про установку модуля: модуль ставится
#    зависимостью usbhasp (kernel-modules-usb-vhci).
# В комментариях spec не пишем знак процента: rpm раскрывает макросы и в них.

%define gitcommit bc2e85af62f7df0c35fab81a0bed349ba32ce3a8

Name: libusb_vhci
Version: 0.9
Release: alt12
Summary: Userspace library for the usb-vhci kernel module
License: BSD-3-Clause
Group: System/Libraries
Url: https://github.com/voregnev/libusb_vhci
Packager: antioff <nobody@altlinux.org>

Source0: %name-%version.tar
# Параметр с именем errno в usb_vhci_from_errno и
# usb_vhci_from_iso_packets_errno: errno это макрос glibc, параметр
# становился указателем на функцию, и вызов падал. Переименован в err.
Patch0: libusb_vhci-errno-param.patch

BuildRequires: gcc-c++

%description
libusb_vhci is a library for the usb-vhci kernel module (Virtual Host
Controller Interface). It lets a userspace program emulate USB devices
attached to a virtual USB host controller.

%package devel
Summary: Development files for %name
Group: Development/C
Requires: %name = %EVR

%description devel
Headers (libusb_vhci.h and linux/usb-vhci.h) and the shared library link
for building programs with %name.

%prep
%setup
%patch0 -p1
# заголовок модуля ядра кладём туда, где его ищет configure: <linux/usb-vhci.h>
mkdir -p linux
cp src/include/usb-vhci.h linux/

%build
%autoreconf
# -I. : чтобы configure и сборка нашли linux/usb-vhci.h в дереве исходников
%configure --disable-static CPPFLAGS="-I$PWD"
%make_build

%install
%makeinstall_std
install -pDm644 linux/usb-vhci.h %buildroot%_includedir/linux/usb-vhci.h
rm -f %buildroot%_libdir/*.la

%files
%doc AUTHORS COPYING README.md
%_libdir/libusb_vhci.so.0
%_libdir/libusb_vhci.so.0.*

%files devel
%_includedir/libusb_vhci.h
%_includedir/linux/usb-vhci.h
%_libdir/libusb_vhci.so

%changelog
* Fri Dec 18 2026 antioff <nobody@altlinux.org> 0.9-alt12
- Rebuilt for p11 in gear (AfLinux), upstream voregnev bc2e85a.
- Header linux/usb-vhci.h taken from upstream src/include.
- Dropped static library, .so link moved to devel, dropped post messages.
- Fixed usb_vhci_from_errno (parameter named errno clashed with the macro).

* Mon Dec 01 2025 antioff <nobody@altlinux.org> 0.9-alt11
- Rebuild.

* Tue Jan 10 2023 antioff <nobody@altlinux.org> 0.9-alt1
- Initial build.
