%global debug_package %{nil}
%global __strip /bin/true
%global __provides_exclude_from ^/usr/lib/openchamber-web/node_modules/.*$
%global __requires_exclude_from ^/usr/lib/openchamber-web/node_modules/.*$
%global __requires_exclude ^/usr/bin/(node|pwsh|python3)$
# Upstream ships prebuilt native modules (e.g. piper-phonemize.node in 2.9.0)
# whose RUNPATH points into the upstream CI builder; skip check-rpaths
%global __brp_check_rpaths %{nil}

Name:           openchamber-cli
Version:        2.11.1
Release:        5%{?dist}
Summary:        OpenChamber Web Server and CLI
License:        MIT
URL:            https://openchamber.dev/
Source0:        https://github.com/openchamber/openchamber/releases/download/v%{version}/openchamber-web-%{version}.tgz
Source1:        LICENSE-%{version}
Source2:        https://github.com/openchamber/openchamber/archive/refs/tags/v%{version}.tar.gz
ExclusiveArch:  x86_64

Requires:       nodejs24

BuildRequires:  tar
BuildRequires:  nodejs24
BuildRequires:  nodejs24-npm

%description
OpenChamber Web Server and CLI for running OpenChamber on a workstation or
server. This package provides the openchamber-cli command, including API-only and
LAN server modes. It runs on the system Node.js 24 (nodejs24 package); since
OpenChamber 2.8.1 the web package bundles its own OpenCode server, so no
separate OpenCode installation is required.

%prep
echo "8ed3563b9302a8b27b68b686840d18b2b5c78782dbd6b1410da9fa17fd71c627  %{SOURCE0}" | sha256sum --check
echo "e16c588718ed32af0ea5cf9e8435ceeee1fca1695d40540b14bca9a938145f92  %{SOURCE2}" | sha256sum --check
mkdir -p package
tar -xzf %{SOURCE0} --strip-components=1 -C package
mkdir -p account-core-src
tar -xzf %{SOURCE2} --strip-components=2 -C account-core-src \
    openchamber-%{version}/packages/account-core

%build
cd package
# account-core is a private upstream workspace package, so build it from the
# tagged source instead of trying to fetch it from the public npm registry.
node-24 /usr/lib/node_modules_24/npm/bin/npm-cli.js install \
    --prefix ../account-core-src/account-core \
    --omit=dev --ignore-scripts --no-audit --no-fund --no-save typescript@7.0.2
node-24 ../account-core-src/account-core/node_modules/typescript/bin/tsc \
    -p ../account-core-src/account-core/tsconfig.build.json
mkdir -p vendor/account-core
cp ../account-core-src/account-core/package.json vendor/account-core/
cp -a ../account-core-src/account-core/dist ../account-core-src/account-core/vectors \
    vendor/account-core/

# The prebuilt web tarball incorrectly lists the private workspace package as
# a devDependency. Make the locally built runtime module an explicit file dep.
node-24 -e 'const fs = require("node:fs"); const p = JSON.parse(fs.readFileSync("package.json", "utf8")); delete p.devDependencies["@openchamber/account-core"]; p.dependencies["@openchamber/account-core"] = "file:./vendor/account-core"; fs.writeFileSync("package.json", JSON.stringify(p, null, 2) + "\n");'
# nodejs24-npm ships npm-24 only on Fedora 43 and /usr/bin/npm on 44+;
# invoke the versioned npm library through node-24 on every release
node-24 /usr/lib/node_modules_24/npm/bin/npm-cli.js install --omit=dev --ignore-scripts --no-audit --no-fund
# psychoscript is bundled without its nested Acorn dependency, and npm does
# not install that dependency from the bundled package metadata.
node-24 /usr/lib/node_modules_24/npm/bin/npm-cli.js install --omit=dev \
    --ignore-scripts --no-audit --no-fund --no-save acorn@8.16.0

# The bundled psychoscript package declares Acorn as a dependency, but the
# upstream web tarball does not include that nested bundled dependency. npm
# leaves an incomplete directory in its place, so vendor a real copy instead
# of relying on a symlink that may not survive RPM packaging.
rm -rf node_modules/psychoscript/node_modules/acorn
cp -a node_modules/acorn node_modules/psychoscript/node_modules/acorn

%install
mkdir -p %{buildroot}%{_prefix}/lib/openchamber-web
mkdir -p %{buildroot}%{_bindir}
cp -a package/. %{buildroot}%{_prefix}/lib/openchamber-web/
install -Dpm 0644 %{SOURCE1} \
    %{buildroot}%{_datadir}/licenses/%{name}/LICENSE

cat > %{buildroot}%{_bindir}/openchamber-cli <<'EOF'
#!/bin/sh
exec /usr/bin/node-24 /usr/lib/openchamber-web/build/bin/cli.js "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/openchamber-cli

find %{buildroot} -mindepth 1 \( -type f -o -type l \) \
    ! -path '%{buildroot}%{_datadir}/licenses/%{name}/LICENSE' \
    -printf '"/%%P"\n' | sort -u > %{name}.files

%check
node-24 --version
(cd %{buildroot}%{_prefix}/lib/openchamber-web && \
    node-24 --input-type=module -e 'await import("@openchamber/account-core")')
(cd %{buildroot}%{_prefix}/lib/openchamber-web && \
    node-24 --input-type=module -e 'await import("psychoscript")')
node-24 %{buildroot}%{_prefix}/lib/openchamber-web/build/bin/cli.js --version | grep -Fx '%{version}'
node-24 %{buildroot}%{_prefix}/lib/openchamber-web/build/bin/cli.js --help >/dev/null

%files -f %{name}.files
%license %{_datadir}/licenses/%{name}/LICENSE

%changelog
* Mon Dec 21 2026 OpenChamber COPR <noreply@github.com> - 2.11.1-1
- Update web CLI to v2.11.1; run on system Node.js 24 (nodejs24)

* Sat Dec 19 2026 OpenChamber COPR <noreply@github.com> - 2.11.0-1
- Update web CLI to v2.11.0; run on system Node.js 24 (nodejs24)

* Thu Dec 17 2026 OpenChamber COPR <noreply@github.com> - 2.10.2-1
- Update web CLI to v2.10.2; run on system Node.js 24 (nodejs24)

* Tue Dec 15 2026 OpenChamber COPR <noreply@github.com> - 2.10.1-1
- Update web CLI to v2.10.1; run on system Node.js 24 (nodejs24)

* Sat Dec 12 2026 OpenChamber COPR <noreply@github.com> - 2.10.0-5
- Build the private account-core workspace package from the tagged source
- Install account-core as a local runtime dependency for the web CLI

* Sat Dec 12 2026 OpenChamber COPR <noreply@github.com> - 2.10.0-1
- Update web CLI to v2.10.0; run on system Node.js 24 (nodejs24)

* Wed Dec 09 2026 OpenChamber COPR <noreply@github.com> - 2.9.1-1
- Update web CLI to v2.9.1; run on system Node.js 24 (nodejs24)

* Sat Dec 05 2026 OpenChamber COPR <noreply@github.com> - 2.9.0-4
- Quote paths in the generated %files list: upstream 2.9.0 ships an espeak
  voice file named "Mr serious" (with a space), which rpm parsed as a file
  attribute and rejected with 'File must begin with "/"'

* Sat Dec 05 2026 OpenChamber COPR <noreply@github.com> - 2.9.0-3
- Skip check-rpaths: upstream 2.9.0 bundles piper-phonemize.node with a
  RUNPATH pointing into the upstream CI builder

* Sat Dec 05 2026 OpenChamber COPR <noreply@github.com> - 2.9.0-2
- Update web CLI to v2.9.0; run on system Node.js 24 (nodejs24)

* Tue Dec 01 2026 OpenChamber COPR <noreply@github.com> - 2.8.2-2
- Update web CLI to v2.8.2; run on system Node.js 24 (nodejs24)

* Fri Nov 27 2026 OpenChamber COPR <noreply@github.com> - 2.8.1-2
- Fix Fedora 43 build: invoke npm via node-24 and the versioned
  /usr/lib/node_modules_24 path (nodejs24-npm ships no unversioned
  npm there)
- Keep excluding /usr/bin/node from auto-generated requires (the
  bin/cli.js env shebang); nodejs24 provides /usr/bin/node-24

* Fri Nov 27 2026 OpenChamber COPR <noreply@github.com> - 2.8.1-1
- Update web CLI to v2.8.1
- Drop the bundled Node.js tarball; require Fedora's nodejs24 (Node.js 24.14+)
- The web tarball bundles its own OpenCode server since 2.8.1, so no
  separate OpenCode installation is needed

* Sun Nov 22 2026 OpenChamber COPR <noreply@github.com> - 2.8.0-1
- Update web CLI to v2.8.0; keep bundled Node.js 24.22.3

* Fri Nov 20 2026 OpenChamber COPR <noreply@github.com> - 2.7.3-1
- Update web CLI to v2.7.3, use build/bin/cli.js, and keep bundled Node.js 24.22.3

* Mon Nov 16 2026 OpenChamber COPR <noreply@github.com> - 2.7.2-1
- Update web CLI to v2.7.2; keep bundled Node.js 24.22.3

* Fri Nov 13 2026 OpenChamber COPR <noreply@github.com> - 2.7.1-1
- Update web CLI to v2.7.1; keep bundled Node.js 24.22.3
+
 * Thu Nov 12 2026 OpenChamber COPR <noreply@github.com> - 2.7.0-2
- Bundle Node.js 24.22.3 security release
+
 * Mon Nov 09 2026 OpenChamber COPR <noreply@github.com> - 2.7.0-1
- Update web CLI to v2.7.0

* Wed Nov 04 2026 OpenChamber COPR <noreply@github.com> - 2.6.1-1
- Update web CLI to v2.6.1

* Mon Nov 02 2026 OpenChamber COPR <noreply@github.com> - 2.6.0-1
- Update web CLI to v2.6.0

* Mon Oct 26 2026 OpenChamber COPR <noreply@github.com> - 2.5.2-1
- Update web CLI to v2.5.2

* Fri Oct 23 2026 OpenChamber COPR <noreply@github.com> - 2.5.1-1
- Update web CLI to v2.5.1 and bundle Node.js 24.22.1 security release

* Fri Oct 23 2026 OpenChamber COPR <noreply@github.com> - 2.5.0-2
- Bundle Node.js 24.22.1 security release

* Tue Oct 20 2026 OpenChamber COPR <noreply@github.com> - 2.5.0-1
- Update web CLI to v2.5.0

* Mon Oct 19 2026 OpenChamber COPR <noreply@github.com> - 2.4.0-1
- Update web CLI to v2.4.0

* Thu Oct 15 2026 OpenChamber COPR <noreply@github.com> - 2.3.3-1
- Update web CLI to v2.3.3

* Wed Oct 14 2026 OpenChamber COPR <noreply@github.com> - 2.3.2-2
- Exclude shared system directories from the package file list

* Wed Oct 14 2026 OpenChamber COPR <noreply@github.com> - 2.3.2-1
- Package the official OpenChamber web CLI tarball with its declared Node runtime
