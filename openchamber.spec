%global debug_package %{nil}
%global __requires_exclude_from ^/opt/OpenChamber/resources/app\.asar\.unpacked/.*$
%global __strip /bin/true
# Upstream ships prebuilt native modules (e.g. piper-phonemize.node in 2.9.0)
# whose RUNPATH points into the upstream CI builder; skip check-rpaths
%global __brp_check_rpaths %{nil}

Name:           openchamber
Version:        2.12.1
Release:        3%{?dist}
Summary:        Desktop runtime for OpenChamber
License:        MIT
URL:            https://openchamber.dev/
Source0:        https://github.com/openchamber/openchamber/releases/download/v%{version}/OpenChamber-%{version}-linux-x86_64.rpm
ExclusiveArch:  x86_64

BuildRequires:  cpio
BuildRequires:  desktop-file-utils
BuildRequires:  rpm

%description
OpenChamber desktop application, repackaged from the official upstream RPM.

%prep
echo "eecd9a0883614ad176905e443b3a6ada45a0150a864337e83892bda827c58752  %{SOURCE0}" | sha256sum --check

%install
rpm2cpio %{SOURCE0} | cpio --extract --make-directories --quiet --directory %{buildroot}
find %{buildroot} -mindepth 1 \( -type f -o -type l \) -printf '"/%%P"\n' | sort > %{name}.files

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/openchamber.desktop

%files -f %{name}.files

%changelog
* Sun Dec 27 2026 OpenChamber COPR <noreply@github.com> - 2.12.1-1
- Update to OpenChamber 2.12.1

* Thu Dec 24 2026 OpenChamber COPR <noreply@github.com> - 2.12.0-1
- Update to OpenChamber 2.12.0

* Tue Dec 22 2026 OpenChamber COPR <noreply@github.com> - 2.11.2-1
- Update to OpenChamber 2.11.2

* Mon Dec 21 2026 OpenChamber COPR <noreply@github.com> - 2.11.1-1
- Update to OpenChamber 2.11.1

* Sat Dec 19 2026 OpenChamber COPR <noreply@github.com> - 2.11.0-1
- Update to OpenChamber 2.11.0

* Thu Dec 17 2026 OpenChamber COPR <noreply@github.com> - 2.10.2-1
- Update to OpenChamber 2.10.2

* Tue Dec 15 2026 OpenChamber COPR <noreply@github.com> - 2.10.1-1
- Update to OpenChamber 2.10.1

* Sat Dec 12 2026 OpenChamber COPR <noreply@github.com> - 2.10.0-1
- Update to OpenChamber 2.10.0

* Wed Dec 09 2026 OpenChamber COPR <noreply@github.com> - 2.9.1-1
- Update to OpenChamber 2.9.1

* Sat Dec 05 2026 OpenChamber COPR <noreply@github.com> - 2.9.0-3
- Quote paths in the generated %files list: upstream 2.9.0 ships an espeak
  voice file named "Mr serious" (with a space), which rpm parsed as a file
  attribute and rejected with 'File must begin with "/"'

* Sat Dec 05 2026 OpenChamber COPR <noreply@github.com> - 2.9.0-2
- Skip check-rpaths: upstream 2.9.0 bundles piper-phonemize.node with a
  RUNPATH pointing into the upstream CI builder

* Sat Dec 05 2026 OpenChamber COPR <noreply@github.com> - 2.9.0-1
- Update to OpenChamber 2.9.0

* Tue Dec 01 2026 OpenChamber COPR <noreply@github.com> - 2.8.2-1
- Update to OpenChamber 2.8.2

* Fri Nov 27 2026 OpenChamber COPR <noreply@github.com> - 2.8.1-1
- Update to OpenChamber 2.8.1

* Sun Nov 22 2026 OpenChamber COPR <noreply@github.com> - 2.8.0-1
- Update to OpenChamber 2.8.0

* Fri Nov 20 2026 OpenChamber COPR <noreply@github.com> - 2.7.3-1
- Update to OpenChamber 2.7.3

* Mon Nov 16 2026 OpenChamber COPR <noreply@github.com> - 2.7.2-1
- Update to OpenChamber 2.7.2

* Fri Nov 13 2026 OpenChamber COPR <noreply@github.com> - 2.7.1-1
- Update to OpenChamber 2.7.1
+
 * Mon Nov 09 2026 OpenChamber COPR <noreply@github.com> - 2.7.0-1
- Update to OpenChamber 2.7.0

* Wed Nov 04 2026 OpenChamber COPR <noreply@github.com> - 2.6.1-1
- Update to OpenChamber 2.6.1

* Mon Nov 02 2026 OpenChamber COPR <noreply@github.com> - 2.6.0-1
- Update to OpenChamber 2.6.0

* Mon Oct 26 2026 OpenChamber COPR <noreply@github.com> - 2.5.2-1
- Update to OpenChamber 2.5.2

* Fri Oct 23 2026 OpenChamber COPR <noreply@github.com> - 2.5.1-1
- Update to OpenChamber 2.5.1

* Tue Oct 20 2026 OpenChamber COPR <noreply@github.com> - 2.5.0-1
- Update to OpenChamber 2.5.0

* Mon Oct 19 2026 OpenChamber COPR <noreply@github.com> - 2.4.0-1
- Update to OpenChamber 2.4.0

* Thu Oct 15 2026 OpenChamber COPR <noreply@github.com> - 2.3.3-1
- Repackage the official upstream desktop RPM

* Wed Oct 14 2026 OpenChamber COPR <noreply@github.com> - 2.3.2-2
- Exclude shared system directories from the package file list

* Wed Oct 14 2026 OpenChamber COPR <noreply@github.com> - 2.3.2-1
- Repackage the official upstream desktop RPM

* Tue Oct 13 2026 OK <o.kraievyi@gmail.com> - 2.3.1-1
- Update to 2.3.1
- Mobile: start a session from Shortcuts and Siri on iOS 18
- Antigravity card with 5-hour and weekly limits
- "View repository on GitHub/GitLab" in repository menu
- Configure panels: drag to reorder in the rail
- Fix mobile connect/drop/reconnect loop on slow servers
- Fix GitHub PR actions in unlinked repositories
- Many other fixes and improvements
