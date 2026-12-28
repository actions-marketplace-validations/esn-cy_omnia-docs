#!/usr/bin/env python3
"""Apply unified Omnia Docs styling to PHPDoc, Dokka, Kover, and PHPUnit HTML outputs."""

from __future__ import annotations

import argparse
import html
import re
import shutil
import tomllib
from pathlib import Path

THEME_INIT_SCRIPT = """<script>
  (function() {
    var storage = localStorage.getItem("dokka-dark-mode");
    if (storage == null) {
      var osDarkMode = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
      if (osDarkMode === true) {
        document.documentElement.classList.add("theme-dark");
      }
    } else {
      if (JSON.parse(storage) === true) {
        document.documentElement.classList.add("theme-dark");
      }
    }
  })();
</script>"""

THEME_TOGGLE_SCRIPT = """<script>
  (function() {
    var btn = document.getElementById('theme-toggle-button');
    if (!btn) return;
    btn.addEventListener('click', function() {
      var isDark = document.documentElement.classList.toggle('theme-dark');
      localStorage.setItem('dokka-dark-mode', JSON.stringify(isDark));
    });
  })();
</script>"""

BODY_OPEN_RE = re.compile(r"<body\b[^>]*>", re.IGNORECASE)


def _load_project_meta(repo_root: Path, docs_dir: Path) -> dict[str, object]:
    config_path = docs_dir / "zensical.toml"
    project: dict[str, object] = {}
    if config_path.exists():
        try:
            project = tomllib.loads(config_path.read_text(encoding="utf-8")).get("project", {})
        except Exception:
            project = {}

    site_name = str(project.get("site_name", "")).strip() or repo_root.resolve().name or "Documentation"
    site_url = str(project.get("site_url", "")).strip()
    if site_url:
        site_url = site_url.rstrip("/") + "/"
    repo_url = str(project.get("repo_url", "")).strip().rstrip("/")
    raw_copyright = str(project.get("copyright", "")).strip()
    copyright_text = html.unescape(raw_copyright) if raw_copyright else ""

    logo_path: Path | None = None
    for candidate in (repo_root / "assets/images/logo.svg", docs_dir / "dokka/logo-icon.svg"):
        if candidate.exists():
            logo_path = candidate
            break

    return {
        "site_name": site_name,
        "site_url": site_url,
        "repo_url": repo_url,
        "copyright": copyright_text,
        "logo_path": logo_path,
    }


def _build_coverage_header(
    path_to_root: str,
    site_name: str,
    site_url: str,
    repo_url: str,
    has_logo: bool,
    has_api: bool,
) -> str:
    docs_href = site_url or f"{path_to_root}../"
    api_href = f"{site_url}api/" if site_url else f"{path_to_root}../api/"
    logo_cls = " has-logo" if has_logo else ""

    nav_links = [
        f'    <a class="omnia-topnav__link" id="homepage-link" href="{html.escape(docs_href)}">',
        '      <span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">menu_book</span>',
        "      <span>Docs</span>",
        "    </a>",
    ]
    if has_api:
        nav_links.extend([
            f'    <a class="omnia-topnav__link" href="{html.escape(api_href)}">',
            '      <span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">api</span>',
            "      <span>API</span>",
            "    </a>",
        ])
    if repo_url:
        nav_links.extend([
            f'    <a class="omnia-topnav__link" href="{html.escape(repo_url)}" target="_blank" rel="noopener noreferrer">',
            '      <span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">code</span>',
            "      <span>GitHub</span>",
            "    </a>",
        ])

    links_html = "\n".join(nav_links)
    return (
        '<header class="navigation theme-dark" id="navigation-wrapper" role="banner">\n'
        f'  <a class="library-name--link{logo_cls}" href="{path_to_root}index.html" tabindex="1">\n'
        f"    <span>{html.escape(site_name)}</span>\n"
        "  </a>\n"
        '  <div class="library-version" id="library-version">Coverage</div>\n'
        '  <input class="omnia-header__menu-button" type="checkbox" id="omnia-menu-button" aria-hidden="true">\n'
        '  <label class="omnia-header__menu-icon" for="omnia-menu-button" aria-label="Toggle navigation menu" title="Menu">\n'
        '    <span class="material-symbols-outlined" aria-hidden="true">menu</span>\n'
        "  </label>\n"
        '  <div class="navigation-controls">\n'
        f"{links_html}\n"
        '    <button class="navigation-controls--btn navigation-controls--btn_theme" id="theme-toggle-button" type="button" aria-label="Switch theme" title="Switch theme">\n'
        "      Switch theme\n"
        "    </button>\n"
        "  </div>\n"
        "</header>"
    )


def style_phpdoc(
    repo_root: Path,
    docs_dir: Path,
    templates_dir: Path,
    has_coverage: bool,
    force: bool,
) -> None:
    target_dir = docs_dir / ".phpdoc/template"
    if target_dir.exists() and not force:
        return

    meta = _load_project_meta(repo_root, docs_dir)
    src_dir = templates_dir / "phpdoc"
    if target_dir.exists():
        shutil.rmtree(target_dir)
    shutil.copytree(src_dir, target_dir)

    has_logo = meta["logo_path"] is not None
    site_name = str(meta["site_name"])
    repo_url = str(meta["repo_url"])
    copyright_text = str(meta["copyright"])

    favicon_tag = '<link rel="icon" type="image/svg+xml" href="../assets/images/logo.svg"/>' if has_logo else ""
    logo_img = (
        f'<img src="../assets/images/logo.svg" alt="{html.escape(site_name)} Logo" class="omnia-brand__logo"/>'
        if has_logo
        else ""
    )
    copyright_html = f"<span>{html.escape(copyright_text)}</span>" if copyright_text else "<span></span>"

    coverage_item = ""
    if has_coverage:
        coverage_item = (
            '    <li class="phpdocumentor-topnav__menu-item">\n'
            '      <a href="../coverage/" class="omnia-topnav__link">\n'
            '        <span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">fact_check</span>\n'
            "        <span>Coverage</span>\n"
            "      </a>\n"
            "    </li>"
        )

    github_item = ""
    if repo_url:
        github_item = (
            '    <li class="phpdocumentor-topnav__menu-item">\n'
            f'      <a href="{html.escape(repo_url)}" target="_blank" rel="noopener noreferrer" class="omnia-topnav__link">\n'
            '        <span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">code</span>\n'
            "        <span>GitHub</span>\n"
            "      </a>\n"
            "    </li>"
        )

    layout_path = target_dir / "layout.html.twig"
    layout_text = (
        layout_path.read_text(encoding="utf-8")
        .replace("__FAVICON_TAG__", favicon_tag)
        .replace("__COPYRIGHT_HTML__", copyright_html)
    )
    layout_path.write_text(layout_text, encoding="utf-8")

    header_title_path = target_dir / "components/header-title.html.twig"
    header_title_path.write_text(
        header_title_path.read_text(encoding="utf-8").replace("__LOGO_IMG__", logo_img),
        encoding="utf-8",
    )

    topnav_path = target_dir / "components/topnav.html.twig"
    topnav_text = (
        topnav_path.read_text(encoding="utf-8")
        .replace("__COVERAGE_ITEM__", coverage_item)
        .replace("__GITHUB_ITEM__", github_item)
    )
    topnav_path.write_text(topnav_text, encoding="utf-8")


def style_dokka(
    repo_root: Path,
    docs_dir: Path,
    output_dir: Path,
    templates_dir: Path,
    has_coverage: bool,
) -> None:
    if not output_dir.exists():
        return

    meta = _load_project_meta(repo_root, docs_dir)
    site_url = str(meta["site_url"])
    repo_url = str(meta["repo_url"])
    logo_path: Path | None = meta["logo_path"]  # type: ignore[assignment]

    styles_dir = output_dir / "styles"
    styles_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates_dir / "common/omnia-common.css", styles_dir / "omnia-common.css")
    shutil.copy2(templates_dir / "dokka/omnia-dokka.css", styles_dir / "omnia-dokka.css")

    if logo_path:
        images_dir = output_dir / "images"
        images_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(logo_path, images_dir / "logo-icon.svg")

    theme_btn_re = re.compile(
        r'(<button\b[^>]*id="theme-toggle-button"[^>]*>.*?</button>)',
        re.DOTALL,
    )
    dokka_home_re = re.compile(
        r'<a\b[^>]*class="[^"]*navigation-controls--btn_homepage[^"]*"[^>]*>.*?</a>\s*',
        re.DOTALL,
    )

    for html_file in output_dir.rglob("*.html"):
        rel_path = html_file.relative_to(output_dir).as_posix()
        depth = rel_path.count("/")
        path_to_root = "../" * depth
        content = html_file.read_text(encoding="utf-8")
        updated = content

        if "omnia-dokka.css" not in updated and "</head>" in updated:
            css_link = f'<link href="{path_to_root}styles/omnia-dokka.css" rel="Stylesheet">'
            updated = updated.replace("</head>", f"{css_link}\n</head>", 1)

        if "omnia-topnav__link" not in updated and theme_btn_re.search(updated):
            updated = dokka_home_re.sub("", updated)
            docs_href = site_url or f"{path_to_root}../"
            coverage_href = f"{site_url}coverage/" if site_url else f"{path_to_root}../coverage/"
            links = [
                f'<a class="omnia-topnav__link" id="homepage-link" href="{html.escape(docs_href)}">'
                '<span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">menu_book</span>'
                "<span>Docs</span></a>"
            ]
            if has_coverage:
                links.append(
                    f'<a class="omnia-topnav__link" href="{html.escape(coverage_href)}">'
                    '<span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">fact_check</span>'
                    "<span>Coverage</span></a>"
                )
            if repo_url:
                links.append(
                    f'<a class="omnia-topnav__link" href="{html.escape(repo_url)}" target="_blank" rel="noopener noreferrer">'
                    '<span class="material-symbols-outlined omnia-topnav__icon" aria-hidden="true">code</span>'
                    "<span>GitHub</span></a>"
                )
            menu_prefix = (
                '<input class="omnia-header__menu-button" type="checkbox" id="omnia-menu-button" aria-hidden="true">\n'
                '<label class="omnia-header__menu-icon" for="omnia-menu-button" aria-label="Toggle navigation menu" title="Menu">\n'
                '  <span class="material-symbols-outlined" aria-hidden="true">more_vert</span>\n'
                "</label>\n"
                '<div class="omnia-topnav__menu">\n'
                + "\n".join(links)
                + "\n"
            )
            updated = theme_btn_re.sub(
                lambda m: f"{menu_prefix}{m.group(1)}\n</div>",
                updated,
                count=1,
            )

        if updated != content:
            html_file.write_text(updated, encoding="utf-8")


def style_kover(
    repo_root: Path,
    docs_dir: Path,
    output_dir: Path,
    templates_dir: Path,
    has_api: bool,
) -> None:
    if not output_dir.exists():
        return

    meta = _load_project_meta(repo_root, docs_dir)
    site_name = str(meta["site_name"])
    site_url = str(meta["site_url"])
    repo_url = str(meta["repo_url"])
    copyright_text = str(meta["copyright"])
    logo_path: Path | None = meta["logo_path"]  # type: ignore[assignment]

    css_dir = output_dir / "css"
    css_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates_dir / "common/dokka-defaults.css", css_dir / "dokka-defaults.css")
    shutil.copy2(templates_dir / "common/omnia-common.css", css_dir / "omnia-common.css")
    shutil.copy2(templates_dir / "common/omnia-coverage.css", css_dir / "omnia-coverage.css")
    shutil.copy2(templates_dir / "kover/omnia-kover.css", css_dir / "coverage.css")

    img_dir = output_dir / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates_dir / "common/theme-toggle.svg", img_dir / "theme-toggle.svg")
    if logo_path:
        shutil.copy2(logo_path, img_dir / "logo-icon.svg")

    for html_file in output_dir.rglob("*.html"):
        content = html_file.read_text(encoding="utf-8")
        if 'id="navigation-wrapper"' in content:
            continue

        rel_path = html_file.relative_to(output_dir).as_posix()
        depth = rel_path.count("/")
        path_to_root = "../" * depth

        head_inject = THEME_INIT_SCRIPT
        if logo_path:
            head_inject = f'<link href="{path_to_root}img/logo-icon.svg" rel="icon" type="image/svg+xml">\n{head_inject}'

        header_html = _build_coverage_header(
            path_to_root=path_to_root,
            site_name=site_name,
            site_url=site_url,
            repo_url=repo_url,
            has_logo=logo_path is not None,
            has_api=has_api,
        )

        updated = content.replace("</head>", f"{head_inject}\n</head>", 1)
        updated = BODY_OPEN_RE.sub(
            lambda m: f'{m.group(0)}\n{header_html}\n<div class="omnia-scroll-container"><div id="top"></div>',
            updated,
            count=1,
        )

        meta_lines = '<span>Generated by <a href="https://kotlin.github.io/kotlinx-kover/" target="_blank" rel="noopener noreferrer">Kover</a></span>'
        if copyright_text:
            meta_lines += f"<span>{html.escape(copyright_text)}</span>"
        kover_footer = (
            '<footer class="omnia-footer"><div class="omnia-footer--container">'
            '<a href="#top" class="omnia-footer__top" aria-label="Back to top" title="Back to top">'
            '<span class="material-symbols-outlined" aria-hidden="true">vertical_align_top</span>'
            "</a>"
            f'<div class="omnia-footer__meta">{meta_lines}</div>'
            "</div></footer>"
        )
        if '<div class="footer">' in updated:
            updated = re.sub(r'<div class="footer">.*?</div>\s*</body>', f"</div>\n{kover_footer}\n{THEME_TOGGLE_SCRIPT}\n</body>", updated, count=1, flags=re.DOTALL)
        else:
            updated = updated.replace("</body>", f"</div>\n{kover_footer}\n{THEME_TOGGLE_SCRIPT}\n</body>", 1)

        html_file.write_text(updated, encoding="utf-8")


def style_phpunit(
    repo_root: Path,
    docs_dir: Path,
    output_dir: Path,
    templates_dir: Path,
    has_api: bool,
) -> None:
    if not output_dir.exists():
        return

    meta = _load_project_meta(repo_root, docs_dir)
    site_name = str(meta["site_name"])
    site_url = str(meta["site_url"])
    repo_url = str(meta["repo_url"])
    copyright_text = str(meta["copyright"])
    logo_path: Path | None = meta["logo_path"]  # type: ignore[assignment]

    css_dir = output_dir / "_css"
    css_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates_dir / "common/dokka-defaults.css", css_dir / "dokka-defaults.css")
    shutil.copy2(templates_dir / "common/omnia-common.css", css_dir / "omnia-common.css")
    shutil.copy2(templates_dir / "common/omnia-coverage.css", css_dir / "omnia-coverage.css")
    shutil.copy2(templates_dir / "phpunit/omnia-phpunit.css", css_dir / "custom.css")

    img_dir = output_dir / "_img"
    img_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(templates_dir / "common/theme-toggle.svg", img_dir / "theme-toggle.svg")
    if logo_path:
        shutil.copy2(logo_path, img_dir / "logo-icon.svg")

    meta_lines = '<span>Generated by <a href="https://phpunit.de/" target="_blank" rel="noopener noreferrer">PHPUnit</a></span>'
    if copyright_text:
        meta_lines += f"<span>{html.escape(copyright_text)}</span>"
    footer_html = (
        '<footer class="omnia-footer">'
        '<div class="omnia-footer--container">'
        '<a href="#top" class="omnia-footer__top" aria-label="Back to top" title="Back to top">'
        '<span class="material-symbols-outlined" aria-hidden="true">vertical_align_top</span>'
        "</a>"
        f'<div class="omnia-footer__meta">{meta_lines}</div>'
        "</div>"
        "</footer>"
    )

    for html_file in output_dir.rglob("*.html"):
        content = html_file.read_text(encoding="utf-8")
        if 'id="navigation-wrapper"' in content:
            continue

        rel_path = html_file.relative_to(output_dir).as_posix()
        depth = rel_path.count("/")
        path_to_root = "../" * depth

        head_inject = THEME_INIT_SCRIPT
        if logo_path:
            head_inject = (
                f'<link href="{path_to_root}_img/logo-icon.svg" rel="icon" type="image/svg+xml">\n{head_inject}'
            )

        header_html = _build_coverage_header(
            path_to_root=path_to_root,
            site_name=site_name,
            site_url=site_url,
            repo_url=repo_url,
            has_logo=logo_path is not None,
            has_api=has_api,
        )

        updated = content.replace("</head>", f"{head_inject}\n</head>", 1)
        updated = BODY_OPEN_RE.sub(
            lambda m: f'{m.group(0)}\n{header_html}\n<div class="omnia-scroll-container"><div id="top"></div>',
            updated,
            count=1,
        )
        updated = updated.replace("</body>", f"</div>\n{footer_html}\n{THEME_TOGGLE_SCRIPT}\n</body>", 1)
        html_file.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply unified Omnia Docs theme to API and coverage outputs.")
    subparsers = parser.add_subparsers(dest="engine", required=True)

    def add_common(sub: argparse.ArgumentParser) -> None:
        sub.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Caller repository root")
        sub.add_argument("--docs-dir", type=Path, default=Path("docs"), help="Directory containing zensical.toml")
        sub.add_argument(
            "--templates-dir",
            type=Path,
            default=Path(__file__).resolve().parent.parent / "templates",
            help="Omnia Docs templates directory",
        )

    p_phpdoc = subparsers.add_parser("phpdoc")
    add_common(p_phpdoc)
    p_phpdoc.add_argument("--has-coverage", action="store_true", help="Include Coverage link in topnav")
    p_phpdoc.add_argument("--force", action="store_true", help="Overwrite existing .phpdoc/template")

    p_dokka = subparsers.add_parser("dokka")
    add_common(p_dokka)
    p_dokka.add_argument("--output-dir", type=Path, required=True, help="Dokka HTML output directory")
    p_dokka.add_argument("--has-coverage", action="store_true", help="Include Coverage link in topnav")

    p_kover = subparsers.add_parser("kover")
    add_common(p_kover)
    p_kover.add_argument("--output-dir", type=Path, required=True, help="Kover HTML output directory")
    p_kover.add_argument("--has-api", action="store_true", help="Include API link in topnav")

    p_phpunit = subparsers.add_parser("phpunit")
    add_common(p_phpunit)
    p_phpunit.add_argument("--output-dir", type=Path, required=True, help="PHPUnit HTML coverage directory")
    p_phpunit.add_argument("--has-api", action="store_true", help="Include API link in topnav")

    args = parser.parse_args()
    docs_dir = args.docs_dir if args.docs_dir.is_absolute() else (args.repo_root / args.docs_dir)

    if args.engine == "phpdoc":
        style_phpdoc(args.repo_root, docs_dir, args.templates_dir, args.has_coverage, args.force)
    elif args.engine == "dokka":
        style_dokka(args.repo_root, docs_dir, args.output_dir, args.templates_dir, args.has_coverage)
    elif args.engine == "kover":
        style_kover(args.repo_root, docs_dir, args.output_dir, args.templates_dir, args.has_api)
    elif args.engine == "phpunit":
        style_phpunit(args.repo_root, docs_dir, args.output_dir, args.templates_dir, args.has_api)


if __name__ == "__main__":
    main()
