#%def_disable static
%{?optflags_lto:%global optflags_lto %optflags_lto -ffat-lto-objects}
%define karch %ix86 x86_64 aarch64 ppc64le

Summary:        Userspace lbrary for usb-vhci kernel module
Name:           libusb_vhci
Version:        0.9
Release:        alt11
Packager:	antioff <nobody@altlinux.org>
License:        GPLv2
URL:            https://github.com/voregnev/libusb_vhci.git
Group:          System/Libraries
Source0:        %{name}-%{version}.tar.bz2
Source1:        linux.tar.bz2
#BuildArch: 	x86_64


BuildRequires: gcc-c++
#Requires: kernel-modules-usb-vhci-std-def

%description
The native Linux userspace tools for usb-vhci kernel module 

%package devel
Summary: Headers and static for %name
Group: Development/C
Requires: %name = %version-%release

%description devel
Static lbrary and headers for %name


%prep
%setup -n libusb_vhci -a1

%build
export CPPFLAGS="-I./"

%autoreconf
%configure
%make

%make

%install
%makeinstall_std

mkdir -p %{buildroot}%{_includedir}/linux
mkdir -p %{buildroot}%{_sbindir}

install -m 0644 linux/usb-vhci.h  %{buildroot}%{_includedir}/linux/

%post
echo "apt-get install kernel-modules-usb-vhci-std-def"

%files
%{_libdir}/libusb_vhci.so
%{_libdir}/libusb_vhci.so.0
%{_libdir}/libusb_vhci.so.0.0.0

%files devel
%{_includedir}/linux/usb-vhci.h
%{_includedir}/libusb_vhci.h
%{_libdir}/libusb_vhci.a

%changelog
* Thu Dec 1 2025 antioff <nobody@altlinux.org> 0.9-alt11
* Thu Jan 10 2023 antioff <nobody@altlinux.org> 0.9-alt1
- Initial build.
