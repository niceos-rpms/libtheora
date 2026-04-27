%bcond_with     bootstrap
%bcond_with     devel_docs
%bcond_with     32bit

Name:           libtheora
Epoch:          1
Version:        1.1.1
Release:        1%{?dist}
Summary:        Theora video compression codec
Summary(ru):    Видеокодек сжатия Theora

License:        BSD-3-Clause
URL:            http://www.theora.org
Source0:        http://downloads.xiph.org/releases/theora/%{name}-%{version}.tar.xz
Patch0:         https://src.fedoraproject.org/rpms/libtheora/raw/rawhide/f/libtheora-1.1.1-fix-pp_sharp_mod-calc.patch
Patch1:         https://src.fedoraproject.org/rpms/libtheora/raw/rawhide/f/libtheora-1.1.1-libpng16.patch
Patch2:         https://src.fedoraproject.org/rpms/libtheora/raw/rawhide/f/libtheora-1.1.1-libm.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  gcc
BuildRequires:  libtool
BuildRequires:  make

BuildRequires:  libogg-devel >= 1.3.5
BuildRequires:  libpng-devel
BuildRequires:  libvorbis-devel
# BuildRequires:  SDL-devel

%if %{with devel_docs}
BuildRequires:  doxygen
BuildRequires:  tetex-latex
BuildRequires:  transfig
%endif

%description
Theora is Xiph.Org's first publicly released video codec, intended for use
within the Ogg project's multimedia streaming system. Theora is derived directly
from On2's VP3 codec; currently the two are nearly identical.

%description -l ru
Theora — первый публично выпущенный видеокодек Xiph.Org, предназначенный для
использования в мультимедийной системе потоковой передачи проекта Ogg. Theora
напрямую основан на кодеке VP3 (On2); в текущем виде они почти идентичны.

%package        devel
Summary:        Development files for Theora
Summary(ru):    Файлы для разработки Theora
Requires:       libogg-devel >= 1.3.5
Requires:       %{name}%{?_isa} = %{epoch}:%{version}-%{release}

%description -n %{name}-devel
The libtheora-devel package contains the header files needed to develop
applications with libtheora.

%description -l ru -n %{name}-devel
Пакет libtheora-devel содержит заголовочные файлы, необходимые для разработки
приложений с использованием libtheora.

%if %{with devel_docs}
%package        devel-docs
Summary:        Documentation for developing Theora applications
Summary(ru):    Документация для разработки под Theora
BuildArch:      noarch

%description -n %{name}-devel-docs
The libtheora-devel-docs package contains the documentation needed to develop
applications with libtheora.

%description -l ru -n %{name}-devel-docs
Пакет содержит документацию, необходимую для разработки приложений с
использованием libtheora.
%endif

%package        -n theora-tools
Summary:        Command line tools for Theora videos
Summary(ru):    Консольные утилиты для Theora
Requires:       %{name}%{?_isa} = %{epoch}:%{version}-%{release}

%description -n theora-tools
The theora-tools package contains simple command line tools for use with theora
bitstreams.

%description -l ru -n theora-tools
Пакет theora-tools содержит простые консольные утилиты для работы с потоками Theora.

%if %{with 32bit}
%package_32bit
%endif

%prep
%setup -q
%patch -P0 -p1
%patch -P1 -p0 -b .libpng16
%patch -P2 -p1

%build
# RU: Не подмешиваем upstream-овские CFLAGS.
# EN: Do not inject upstream-provided CFLAGS.
sed -i 's/CFLAGS="$CFLAGS $cflags_save"/CFLAGS="$cflags_save"/g' configure

mkdir -pv build64
cp -vr examples build64/examples
pushd build64
%configure64 --enable-shared --disable-static
# RU: Убираем rpath из libtool.
# EN: Strip rpath handling from libtool.
sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool
%make_build
popd

%if %{with 32bit}
mkdir -pv build32
pushd build32
%configure32 --enable-shared --disable-static
# RU: Убираем rpath из libtool.
# EN: Strip rpath handling from libtool.
sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool
%make_build
popd
%endif

%if %{with devel_docs}
make -C doc/spec %{?_smp_mflags}
%endif

%install
%make64_install
%if %{with 32bit}
%make32_install
%endif
find %{buildroot} -type f -name '*.la' -delete

pushd build64
# RU: Утилиты/примеры устанавливаем в отдельный пакет theora-tools.
# EN: Install utilities/examples into a separate theora-tools subpackage.
install -d -m 0755 %{buildroot}%{_bindir}
install -p -m 0755 examples/.libs/dump_video      %{buildroot}%{_bindir}/theora_dump_video
install -p -m 0755 examples/.libs/encoder_example %{buildroot}%{_bindir}/theora_encode
# install -p -m 0755 examples/.libs/player_example  %{buildroot}%{_bindir}/theora_player
install -p -m 0755 examples/.libs/png2theora      %{buildroot}%{_bindir}/png2theora
popd

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%license COPYING
%doc README
%{_libdir}/*.so.*

%files devel
%{_includedir}/theora
%{_libdir}/*.so
%{_libdir}/pkgconfig/theora*.pc

%if %{with devel_docs}
%files devel-docs
%doc doc/libtheora/html doc/vp3-format.txt doc/spec/Theora.pdf
%doc doc/color.html doc/draft-ietf-avt-rtp-theora-00.txt
%endif

%files -n theora-tools
%{_bindir}/theora_dump_video
%{_bindir}/theora_encode
# %{_bindir}/theora_player
%{_bindir}/png2theora
%{_datadir}/doc/libtheora-1.1.1/*

%if %{with 32bit}
%files_32bit
%endif

%changelog
* Wed Jan 28 2026 NiceOS Team <niceos@ncsgp.ru> - 1:1.1.1-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
