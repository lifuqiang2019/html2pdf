from pathlib import Path
import json
import shutil


BASE_DIR = Path("/Users/lfq/Documents/ticket/pdfToHtml")
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "web" / "static" / "page_templates"
PDF_PAGES_DIR = BASE_DIR / "tmp" / "pdf_pages"

PAGES = [
    ("pdf_page_01_cover", 1, "PDF 第1页 - 封面", "球队比赛报告 PDF 第1页独立模板"),
    ("pdf_page_02_match_info", 2, "PDF 第2页 - 比赛信息", "球队比赛报告 PDF 第2页独立模板"),
    ("pdf_page_03_teams_stats", 3, "PDF 第3页 - 球队统计", "球队比赛报告 PDF 第3页独立模板"),
    ("pdf_page_04_players_stats", 4, "PDF 第4页 - 球员统计", "球队比赛报告 PDF 第4页独立模板"),
    ("pdf_page_06_player_actions", 6, "PDF 第6页 - 球员动作", "球队比赛报告 PDF 第6页独立模板"),
    ("pdf_page_08_passes_distribution", 8, "PDF 第8页 - 传球分布", "球队比赛报告 PDF 第8页独立模板"),
    ("pdf_page_10_challenge_distribution", 10, "PDF 第10页 - 对抗分布", "球队比赛报告 PDF 第10页独立模板"),
    ("pdf_page_11_shots", 11, "PDF 第11页 - 射门", "球队比赛报告 PDF 第11页独立模板"),
    ("pdf_page_28_dangerous_attacks", 28, "PDF 第28页 - 危险进攻", "球队比赛报告 PDF 第28页独立模板"),
    ("pdf_page_29_glossary", 29, "PDF 第29页 - 术语说明", "球队比赛报告 PDF 第29页独立模板"),
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{{ match_name or template_title }}</title>
    <style>
    {{ embedded_css }}
    </style>
</head>
<body>
    <div class="page-shell">
        <div class="page editable-asset" data-asset-key="page_image">
            {{ page_image | safe }}
        </div>
    </div>
</body>
</html>
"""

CSS_TEMPLATE = """* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    background: #fff;
}

@page {
    size: A4 landscape;
    margin: 0;
}

.page-shell {
    width: 297mm;
    height: 210mm;
    overflow: hidden;
    background: #fff;
}

.page {
    position: relative;
    width: 297mm;
    height: 210mm;
    overflow: hidden;
    background: #fff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}

.page .visual-asset,
.page .visual-asset-image,
.page .visual-asset-placeholder {
    width: 100%;
    height: 100%;
}

.page .visual-asset {
    display: flex;
    align-items: stretch;
    justify-content: stretch;
}

.page .visual-asset img,
.page img {
    display: block;
    width: 100% !important;
    height: 100% !important;
    object-fit: fill;
}

.page .visual-asset-placeholder {
    display: flex;
    align-items: center;
    justify-content: center;
    border: 0.2mm dashed #cbd5e1;
    background: #f8fafc;
    color: #94a3b8;
    font-size: 12pt;
    text-align: center;
    padding: 8mm;
}
"""


def create_template(template_id: str, page_no: int, template_name: str, description: str) -> None:
    template_dir = TEMPLATES_DIR / template_id
    asset_dir = STATIC_DIR / template_id

    (template_dir / "output").mkdir(parents=True, exist_ok=True)
    (template_dir / "data").mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)

    src_img = PDF_PAGES_DIR / f"page_{page_no}.png"
    dst_img = asset_dir / "page.png"
    shutil.copy2(src_img, dst_img)

    config = {
        "template_id": template_id,
        "template_name": template_name,
        "version": "1.0.0",
        "description": description,
        "status": "active",
        "sections": [
            {
                "id": "page_asset",
                "title": "页面底图",
                "type": "assets",
                "fields": [
                    {"key": "page_image", "label": "页面底图", "type": "image"}
                ],
            }
        ],
    }

    default_data = {
        "template_title": template_name,
        "match_name": template_name,
        "page_number": page_no,
        "page_image": f"/static/page_templates/{template_id}/page.png",
        "page_image_data": "",
    }

    (template_dir / "config.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (template_dir / "default_data.json").write_text(
        json.dumps(default_data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (template_dir / "stats.html").write_text(HTML_TEMPLATE, encoding="utf-8")
    (template_dir / "styles.css").write_text(CSS_TEMPLATE, encoding="utf-8")


def main() -> None:
    for template_id, page_no, template_name, description in PAGES:
        create_template(template_id, page_no, template_name, description)
    print(f"created {len(PAGES)} templates")


if __name__ == "__main__":
    main()
