from pathlib import Path
from PIL import Image
import json


BASE = Path("/Users/lfq/Documents/ticket/pdfToHtml")
TEMPLATES_DIR = BASE / "templates"
STATIC_DIR = BASE / "web" / "static" / "page_templates"
PDF_DIR = BASE / "tmp" / "pdf_pages"


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def crop_regions(page_no: int, template_id: str, regions: dict[str, tuple[int, int, int, int]]) -> None:
    img = Image.open(PDF_DIR / f"page_{page_no}.png")
    out = STATIC_DIR / template_id
    out.mkdir(parents=True, exist_ok=True)
    for name, box in regions.items():
        img.crop(box).save(out / f"{name}.png")


COMMON_HEADER_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: "PT Sans Narrow", "Arial Narrow", Arial, sans-serif; background: #f7f7f7; color: #111; }
@page { size: A4 landscape; margin: 0; }
.page-shell { width: 297mm; height: 210mm; overflow: hidden; background: #f7f7f7; }
.page { position: relative; width: 297mm; height: 210mm; padding: 6mm 11mm 8mm 11mm; background: #f7f7f7; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.top-brand { position: relative; height: 10mm; border-bottom: .3mm solid #444; }
.brand-logo { position: absolute; left: 0; top: .4mm; color: #00924d; font-size: 8.5mm; font-weight: 800; line-height: 1; }
.brand-logo sup { font-size: 3mm; vertical-align: top; }
.brand-center { position: absolute; left: 50%; top: .2mm; transform: translateX(-50%); text-align: center; text-transform: uppercase; }
.scoreline { font-size: 3mm; font-weight: 700; letter-spacing: .25mm; }
.subtitle { margin-top: .5mm; font-size: 2mm; letter-spacing: .45mm; }
.page-number { position: absolute; right: 0; top: .5mm; font-size: 2.5mm; }
.editable-asset .visual-asset, .editable-asset .visual-asset-image, .editable-asset .visual-asset-placeholder, .editable-asset img { width: 100%; height: 100%; }
.editable-asset .visual-asset { display: flex; align-items: stretch; justify-content: stretch; }
.editable-asset .visual-asset img, .editable-asset img { display: block; width: 100% !important; height: 100% !important; object-fit: contain; }
.editable-asset .visual-asset-placeholder { display: flex; align-items: center; justify-content: center; border: .2mm dashed #cbd5e1; background: #f8fafc; color: #94a3b8; font-size: 10pt; text-align: center; padding: 4mm; }
"""


def ensure_template_dirs(template_id: str) -> Path:
    template_dir = TEMPLATES_DIR / template_id
    template_dir.mkdir(parents=True, exist_ok=True)
    (template_dir / "output").mkdir(exist_ok=True)
    (template_dir / "data").mkdir(exist_ok=True)
    return template_dir


def build_page_6() -> None:
    template_id = "pdf_page_06_player_actions"
    regions = {
        "card_01": (32, 62, 254, 304),
        "card_02": (285, 62, 507, 304),
        "card_03": (538, 62, 760, 304),
        "card_04": (791, 62, 1013, 304),
        "card_05": (32, 325, 254, 567),
        "card_06": (285, 325, 507, 567),
        "card_07": (538, 325, 760, 567),
        "card_08": (791, 325, 1013, 567),
        "card_09": (32, 586, 254, 828),
        "card_10": (285, 586, 507, 828),
        "card_11": (538, 586, 760, 828),
        "card_12": (791, 586, 1013, 828),
        "legend": (760, 798, 1234, 852),
    }
    crop_regions(6, template_id, regions)
    template_dir = ensure_template_dirs(template_id)
    card_fields = [{"key": f"card_{i:02d}", "label": f"球员卡片{i:02d}", "type": "image"} for i in range(1, 13)]
    card_fields.append({"key": "legend_image", "label": "底部图例", "type": "image"})
    write_json(template_dir / "config.json", {
        "template_id": template_id,
        "template_name": "PDF 第6页 - 球员动作",
        "version": "1.1.0",
        "description": "球队比赛报告 PDF 第6页独立模板",
        "status": "active",
        "sections": [
            {
                "id": "header_info",
                "title": "头部信息",
                "fields": [
                    {"key": "scoreline", "label": "比分标题", "type": "text"},
                    {"key": "subtitle", "label": "副标题", "type": "text"},
                    {"key": "page_number", "label": "页码", "type": "number"},
                ],
            },
            {"id": "cards", "title": "页面图片", "type": "assets", "fields": card_fields},
        ],
    })
    default_data = {
        "template_title": "PDF 第6页 - 球员动作",
        "match_name": "TOTTENHAM 2-0 ARSENAL",
        "scoreline": "TOTTENHAM 2-0 ARSENAL",
        "subtitle": "PLAYERS ACTIONS - TOTTENHAM",
        "page_number": 6,
        "legend_image": f"/static/page_templates/{template_id}/legend.png",
    }
    for i in range(1, 13):
        default_data[f"card_{i:02d}"] = f"/static/page_templates/{template_id}/card_{i:02d}.png"
    write_json(template_dir / "default_data.json", default_data)
    write_text(template_dir / "stats.html", """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{ match_name or template_title }}</title><style>{{ embedded_css }}</style></head>
<body>
<div class="page-shell">
  <div class="page">
    <div class="top-brand">
      <div class="brand-logo">InStat<sup>®</sup></div>
      <div class="brand-center"><div class="scoreline">{{ scoreline }}</div><div class="subtitle">{{ subtitle }}</div></div>
      <div class="page-number">{{ page_number }}</div>
    </div>
    <div class="cards-grid">
      {% for i in range(1, 13) %}
      {% set key = 'card_%02d'|format(i) %}
      <div class="player-card">
        <div class="editable-asset" data-asset-key="{{ key }}">{{ [card_01, card_02, card_03, card_04, card_05, card_06, card_07, card_08, card_09, card_10, card_11, card_12][i-1] | safe }}</div>
      </div>
      {% endfor %}
    </div>
    <div class="legend-wrap editable-asset" data-asset-key="legend_image">{{ legend_image | safe }}</div>
  </div>
</div>
</body>
</html>
""")
    write_text(template_dir / "styles.css", COMMON_HEADER_CSS + """
.cards-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6mm 7mm; margin-top: 6mm; }
.player-card .editable-asset { width: 51.8mm; height: 56mm; }
.legend-wrap { position: absolute; right: 11mm; bottom: 4mm; width: 106mm; height: 9mm; }
""")


def build_page_8() -> None:
    template_id = "pdf_page_08_passes_distribution"
    regions = {
        "passes_distribution_table": (30, 65, 776, 345),
        "key_passes_distribution_table": (30, 350, 776, 678),
        "top5_combinations": (833, 66, 1219, 172),
        "pitch_image": (829, 194, 1222, 816),
    }
    crop_regions(8, template_id, regions)
    template_dir = ensure_template_dirs(template_id)
    write_json(template_dir / "config.json", {
        "template_id": template_id,
        "template_name": "PDF 第8页 - 传球分布",
        "version": "1.1.0",
        "description": "球队比赛报告 PDF 第8页独立模板",
        "status": "active",
        "sections": [
            {
                "id": "header_info",
                "title": "头部信息",
                "fields": [
                    {"key": "scoreline", "label": "比分标题", "type": "text"},
                    {"key": "subtitle", "label": "副标题", "type": "text"},
                    {"key": "page_number", "label": "页码", "type": "number"},
                ],
            },
            {
                "id": "assets",
                "title": "页面图片",
                "type": "assets",
                "fields": [
                    {"key": "passes_distribution_table", "label": "Passes distribution 表", "type": "image"},
                    {"key": "key_passes_distribution_table", "label": "Key passes distribution 表", "type": "image"},
                    {"key": "top5_combinations", "label": "Top5 组合", "type": "image"},
                    {"key": "pitch_image", "label": "右侧球场图", "type": "image"},
                ],
            },
        ],
    })
    write_json(template_dir / "default_data.json", {
        "template_title": "PDF 第8页 - 传球分布",
        "match_name": "TOTTENHAM 2-0 ARSENAL",
        "scoreline": "TOTTENHAM 2-0 ARSENAL",
        "subtitle": "PASSES DISTRIBUTION - TOTTENHAM",
        "page_number": 8,
        "passes_distribution_table": f"/static/page_templates/{template_id}/passes_distribution_table.png",
        "key_passes_distribution_table": f"/static/page_templates/{template_id}/key_passes_distribution_table.png",
        "top5_combinations": f"/static/page_templates/{template_id}/top5_combinations.png",
        "pitch_image": f"/static/page_templates/{template_id}/pitch_image.png",
    })
    write_text(template_dir / "stats.html", """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{ match_name or template_title }}</title><style>{{ embedded_css }}</style></head>
<body>
<div class="page-shell">
  <div class="page">
    <div class="top-brand">
      <div class="brand-logo">InStat<sup>®</sup></div>
      <div class="brand-center"><div class="scoreline">{{ scoreline }}</div><div class="subtitle">{{ subtitle }}</div></div>
      <div class="page-number">{{ page_number }}</div>
    </div>
    <div class="layout">
      <div class="left-stack">
        <div class="asset large editable-asset" data-asset-key="passes_distribution_table">{{ passes_distribution_table | safe }}</div>
        <div class="asset large editable-asset" data-asset-key="key_passes_distribution_table">{{ key_passes_distribution_table | safe }}</div>
      </div>
      <div class="right-stack">
        <div class="asset small editable-asset" data-asset-key="top5_combinations">{{ top5_combinations | safe }}</div>
        <div class="asset pitch editable-asset" data-asset-key="pitch_image">{{ pitch_image | safe }}</div>
      </div>
    </div>
  </div>
</div>
</body>
</html>
""")
    write_text(template_dir / "styles.css", COMMON_HEADER_CSS + """
.layout { display: grid; grid-template-columns: 1fr 92mm; gap: 10mm; margin-top: 6mm; }
.left-stack { display: grid; grid-template-rows: 67mm 67mm; gap: 8mm; }
.right-stack { display: grid; grid-template-rows: 24mm 128mm; gap: 8mm; }
""")


def build_page_10() -> None:
    template_id = "pdf_page_10_challenge_distribution"
    regions = {
        "challenges_table": (31, 68, 778, 344),
        "fouls_table": (31, 360, 778, 663),
        "pitch_image": (830, 105, 1221, 708),
    }
    crop_regions(10, template_id, regions)
    template_dir = ensure_template_dirs(template_id)
    write_json(template_dir / "config.json", {
        "template_id": template_id,
        "template_name": "PDF 第10页 - 对抗分布",
        "version": "1.1.0",
        "description": "球队比赛报告 PDF 第10页独立模板",
        "status": "active",
        "sections": [
            {
                "id": "header_info",
                "title": "头部信息",
                "fields": [
                    {"key": "scoreline", "label": "比分标题", "type": "text"},
                    {"key": "subtitle", "label": "副标题", "type": "text"},
                    {"key": "page_number", "label": "页码", "type": "number"},
                ],
            },
            {
                "id": "assets",
                "title": "页面图片",
                "type": "assets",
                "fields": [
                    {"key": "challenges_table", "label": "Challenges 表", "type": "image"},
                    {"key": "fouls_table", "label": "Fouls 表", "type": "image"},
                    {"key": "pitch_image", "label": "右侧球场图", "type": "image"},
                ],
            },
        ],
    })
    write_json(template_dir / "default_data.json", {
        "template_title": "PDF 第10页 - 对抗分布",
        "match_name": "TOTTENHAM 2-0 ARSENAL",
        "scoreline": "TOTTENHAM 2-0 ARSENAL",
        "subtitle": "CHALLENGE DISTRIBUTION",
        "page_number": 10,
        "challenges_table": f"/static/page_templates/{template_id}/challenges_table.png",
        "fouls_table": f"/static/page_templates/{template_id}/fouls_table.png",
        "pitch_image": f"/static/page_templates/{template_id}/pitch_image.png",
    })
    write_text(template_dir / "stats.html", """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{ match_name or template_title }}</title><style>{{ embedded_css }}</style></head>
<body>
<div class="page-shell">
  <div class="page">
    <div class="top-brand">
      <div class="brand-logo">InStat<sup>®</sup></div>
      <div class="brand-center"><div class="scoreline">{{ scoreline }}</div><div class="subtitle">{{ subtitle }}</div></div>
      <div class="page-number">{{ page_number }}</div>
    </div>
    <div class="layout">
      <div class="left-stack">
        <div class="asset editable-asset" data-asset-key="challenges_table">{{ challenges_table | safe }}</div>
        <div class="asset editable-asset" data-asset-key="fouls_table">{{ fouls_table | safe }}</div>
      </div>
      <div class="right-stack">
        <div class="asset pitch editable-asset" data-asset-key="pitch_image">{{ pitch_image | safe }}</div>
      </div>
    </div>
  </div>
</div>
</body>
</html>
""")
    write_text(template_dir / "styles.css", COMMON_HEADER_CSS + """
.layout { display: grid; grid-template-columns: 1fr 92mm; gap: 10mm; margin-top: 6mm; }
.left-stack { display: grid; grid-template-rows: 67mm 67mm; gap: 8mm; }
.right-stack { padding-top: 7mm; }
.pitch { height: 128mm; }
""")


def build_page_11() -> None:
    template_id = "pdf_page_11_shots"
    regions = {
        "shots_table": (31, 69, 302, 375),
        "zones_chart": (34, 392, 260, 829),
        "legend_image": (947, 56, 1214, 93),
        "first_half_pitch": (312, 84, 764, 771),
        "second_half_pitch": (767, 84, 1222, 771),
        "timeline_row": (312, 770, 1223, 860),
    }
    crop_regions(11, template_id, regions)
    template_dir = ensure_template_dirs(template_id)
    write_json(template_dir / "config.json", {
        "template_id": template_id,
        "template_name": "PDF 第11页 - 射门",
        "version": "1.1.0",
        "description": "球队比赛报告 PDF 第11页独立模板",
        "status": "active",
        "sections": [
            {
                "id": "header_info",
                "title": "头部信息",
                "fields": [
                    {"key": "scoreline", "label": "比分标题", "type": "text"},
                    {"key": "subtitle", "label": "副标题", "type": "text"},
                    {"key": "page_number", "label": "页码", "type": "number"},
                ],
            },
            {
                "id": "assets",
                "title": "页面图片",
                "type": "assets",
                "fields": [
                    {"key": "shots_table", "label": "Shots 表", "type": "image"},
                    {"key": "zones_chart", "label": "Shots zones 图", "type": "image"},
                    {"key": "legend_image", "label": "图例", "type": "image"},
                    {"key": "first_half_pitch", "label": "上半场图", "type": "image"},
                    {"key": "second_half_pitch", "label": "下半场图", "type": "image"},
                    {"key": "timeline_row", "label": "底部时间轴", "type": "image"},
                ],
            },
        ],
    })
    write_json(template_dir / "default_data.json", {
        "template_title": "PDF 第11页 - 射门",
        "match_name": "TOTTENHAM 2-0 ARSENAL",
        "scoreline": "TOTTENHAM 2-0 ARSENAL",
        "subtitle": "SHOTS - TOTTENHAM",
        "page_number": 11,
        "shots_table": f"/static/page_templates/{template_id}/shots_table.png",
        "zones_chart": f"/static/page_templates/{template_id}/zones_chart.png",
        "legend_image": f"/static/page_templates/{template_id}/legend_image.png",
        "first_half_pitch": f"/static/page_templates/{template_id}/first_half_pitch.png",
        "second_half_pitch": f"/static/page_templates/{template_id}/second_half_pitch.png",
        "timeline_row": f"/static/page_templates/{template_id}/timeline_row.png",
    })
    write_text(template_dir / "stats.html", """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{ match_name or template_title }}</title><style>{{ embedded_css }}</style></head>
<body>
<div class="page-shell">
  <div class="page">
    <div class="top-brand">
      <div class="brand-logo">InStat<sup>®</sup></div>
      <div class="brand-center"><div class="scoreline">{{ scoreline }}</div><div class="subtitle">{{ subtitle }}</div></div>
      <div class="page-number">{{ page_number }}</div>
    </div>
    <div class="legend editable-asset" data-asset-key="legend_image">{{ legend_image | safe }}</div>
    <div class="main-layout">
      <div class="left-column">
        <div class="asset shots-table editable-asset" data-asset-key="shots_table">{{ shots_table | safe }}</div>
        <div class="asset zones editable-asset" data-asset-key="zones_chart">{{ zones_chart | safe }}</div>
      </div>
      <div class="right-column">
        <div class="pitches">
          <div class="asset pitch editable-asset" data-asset-key="first_half_pitch">{{ first_half_pitch | safe }}</div>
          <div class="asset pitch editable-asset" data-asset-key="second_half_pitch">{{ second_half_pitch | safe }}</div>
        </div>
        <div class="asset timeline editable-asset" data-asset-key="timeline_row">{{ timeline_row | safe }}</div>
      </div>
    </div>
  </div>
</div>
</body>
</html>
""")
    write_text(template_dir / "styles.css", COMMON_HEADER_CSS + """
.legend { position: absolute; right: 12mm; top: 17mm; width: 68mm; height: 8mm; }
.main-layout { display: grid; grid-template-columns: 64mm 1fr; gap: 8mm; margin-top: 6mm; }
.left-column { display: grid; grid-template-rows: 57mm 97mm; gap: 8mm; }
.right-column { display: grid; grid-template-rows: 138mm 18mm; gap: 7mm; }
.pitches { display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; }
.pitch { height: 138mm; }
""")


def build_page_28() -> None:
    template_id = "pdf_page_28_dangerous_attacks"
    regions = {}
    x1s = [30, 279, 529, 780, 1031]
    x2s = [244, 494, 744, 995, 1247]
    y1s = [61, 451]
    y2s = [427, 817]
    for row in range(2):
        for col in range(5):
            idx = row * 5 + col + 1
            regions[f"panel_{idx:02d}"] = (x1s[col], y1s[row], x2s[col], y2s[row])
    crop_regions(28, template_id, regions)
    template_dir = ensure_template_dirs(template_id)
    write_json(template_dir / "config.json", {
        "template_id": template_id,
        "template_name": "PDF 第28页 - 危险进攻",
        "version": "1.1.0",
        "description": "球队比赛报告 PDF 第28页独立模板",
        "status": "active",
        "sections": [
            {
                "id": "header_info",
                "title": "头部信息",
                "fields": [
                    {"key": "scoreline", "label": "比分标题", "type": "text"},
                    {"key": "subtitle", "label": "副标题", "type": "text"},
                    {"key": "page_number", "label": "页码", "type": "number"},
                ],
            },
            {
                "id": "assets",
                "title": "进攻面板",
                "type": "assets",
                "fields": [{"key": f"panel_{i:02d}", "label": f"进攻面板{i:02d}", "type": "image"} for i in range(1, 11)],
            },
        ],
    })
    default_data = {
        "template_title": "PDF 第28页 - 危险进攻",
        "match_name": "TOTTENHAM 2-0 ARSENAL",
        "scoreline": "TOTTENHAM 2-0 ARSENAL",
        "subtitle": "DANGEROUS ATTACKS FROM OPEN PLAY - ARSENAL",
        "page_number": 28,
    }
    for i in range(1, 11):
        default_data[f"panel_{i:02d}"] = f"/static/page_templates/{template_id}/panel_{i:02d}.png"
    write_json(template_dir / "default_data.json", default_data)
    write_text(template_dir / "stats.html", """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{ match_name or template_title }}</title><style>{{ embedded_css }}</style></head>
<body>
<div class="page-shell">
  <div class="page">
    <div class="top-brand">
      <div class="brand-logo">InStat<sup>®</sup></div>
      <div class="brand-center"><div class="scoreline">{{ scoreline }}</div><div class="subtitle">{{ subtitle }}</div></div>
      <div class="page-number">{{ page_number }}</div>
    </div>
    <div class="panels-grid">
      <div class="panel editable-asset" data-asset-key="panel_01">{{ panel_01 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_02">{{ panel_02 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_03">{{ panel_03 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_04">{{ panel_04 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_05">{{ panel_05 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_06">{{ panel_06 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_07">{{ panel_07 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_08">{{ panel_08 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_09">{{ panel_09 | safe }}</div>
      <div class="panel editable-asset" data-asset-key="panel_10">{{ panel_10 | safe }}</div>
    </div>
  </div>
</div>
</body>
</html>
""")
    write_text(template_dir / "styles.css", COMMON_HEADER_CSS + """
.panels-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 9mm 8mm; margin-top: 6mm; }
.panel { height: 83mm; }
""")


def build_page_29() -> None:
    template_id = "pdf_page_29_glossary"
    template_dir = ensure_template_dirs(template_id)
    write_json(template_dir / "config.json", {
        "template_id": template_id,
        "template_name": "PDF 第29页 - 术语说明",
        "version": "1.1.0",
        "description": "球队比赛报告 PDF 第29页独立模板",
        "status": "active",
        "sections": [
            {
                "id": "header_info",
                "title": "头部信息",
                "fields": [
                    {"key": "scoreline", "label": "比分标题", "type": "text"},
                    {"key": "subtitle", "label": "副标题", "type": "text"},
                    {"key": "page_number", "label": "页码", "type": "number"},
                ],
            },
            {
                "id": "columns",
                "title": "说明文案",
                "fields": [
                    {"key": "column_1", "label": "左列文案", "type": "textarea"},
                    {"key": "column_2", "label": "中列文案", "type": "textarea"},
                    {"key": "column_3", "label": "右列文案", "type": "textarea"},
                ],
            },
        ],
    })
    write_json(template_dir / "default_data.json", {
        "template_title": "PDF 第29页 - 术语说明",
        "match_name": "TOTTENHAM 2-0 ARSENAL",
        "scoreline": "TOTTENHAM 2-0 ARSENAL",
        "subtitle": "NOTES AND GLOSSARY",
        "page_number": 29,
        "column_1": "Ball possession\nAmount of game time, during which a team possesses the ball, expressed in percentage.\n\nAttack\nBall possession with crossing half-way line\n\nCounter-attack\nOpen play attack after the opponent team loses the ball. A counter-attack lasts no longer than 30 sec. Speed of moving to the target in counter-attack - not less than 2,6 meters/sec.\n\nPositional attack\nAn attack in open play or after set pieces (throw-in or free-kick). Positional attack in open play either lasts more than 30 sec or speed of moving to the target in ball possession is less than 2,6 meters/sec\n\nAttack after a free-kick or throw-in\nAn attack which starts with a set piece (corner, throw-in or a free-kick) and its first or second action is a shot on goal or a cross into the box\n\nAttack after a corner\nTeam actions after taking a corner kick up to losing ball or opponent's clearing the ball to the central zone\n\nShot\nDirecting ball to the opponent's goal with the purpose to score. Shots are classified following way: accurate (on target), wide (posts and crossbar included) and shots blocked by the opponent.\n\nxG\nExpected number of goals of a player or a team excluding penalty goals. The number of expected goals is calculated depending on the type of the shot and zone, from which this shot was made.\n\nKey pass\nA pass to a partner who is in a goal scoring position (one-on-one situation, empty net etc.) and a pass to a partner that \"cuts off\" the whole defensive line of the opponent's team (3 and more players) in the attacking phase.",
        "column_2": "Pressing\nThe collective action of the defending team in their half, when the opposing player that possesses the ball is attacked at the distance less than 4-6 meters, and two or more defending players block options for ground passes.\n\nSuccessful pressing\nPressing, which resulted in the ball loss for the attacking team.\n\nTotal actions\nTotal number of all types of passes (incl crosses and set pieces passes), challenges, interceptions, picking ups free balls, dribbles the ball, bad ball controls and all kinds of shots (incl goals), shots saved and goals conceded\n\nChallenges\nAll types of challenges on a field. It is a summary measure, which includes struggle for neutral ball, air challenges, dribbles, tackles, losses of a ball after opponent's tackle.\n\nAir challenge\nA struggle of two opponents for a ball above their shoulders level.\n\nDribble\nActive action of a player possessing the ball, an attempt to pass opponent by using dribbling. When dribbling succeeds, the opponent has unsuccessful tackle registered.\n\nTackle\nActive action of a player who tries to tackle the ball from the player possessing it (the opponent in this case has the loss from tackle registered); counteracting opponent's dribbling is also registered as tackling.\n\nClearance\nDeliberate kicking the ball away, often beyond the field.\n\nPicking up\nRecovering the ball without challenge, due to bad ball control or inaccurate opponent's pass.\n\nInterception\nRecovering the ball after opponent's accurate pass or shot. As opposed to pick up, interception is an active action that interrupts opponent's attack. Interception usually means blocking shots on target or accurate passes.\n\nDribbling\nDeliberate movement of a player possessing the ball (no less then 3 touches)\n\nBad ball controls\nLosing a ball without challenge as a result of an inaccurate action.",
        "column_3": "Goalkeeper's interception\nGoalkeeper's interception of the opponent's pass or goalkeeper's challenge.\n\nRecovered balls\nPlayer's actions (interception, picking up, won challenge) ending opponent's ball possession and giving a chance of making quick counter-attack.\n\nLost balls\nPlayer's actions (inaccurate pass, lost challenge, etc.) that lead to losing a ball. Loss of the ball is not registered if the ball possession is finished with a foul suffered or a shot.",
    })
    write_text(template_dir / "stats.html", """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{ match_name or template_title }}</title><style>{{ embedded_css }}</style></head>
<body>
<div class="page-shell">
  <div class="page">
    <div class="top-brand">
      <div class="brand-logo">InStat<sup>®</sup></div>
      <div class="brand-center"><div class="scoreline">{{ scoreline }}</div><div class="subtitle">{{ subtitle }}</div></div>
      <div class="page-number">{{ page_number }}</div>
    </div>
    <div class="columns">
      <div class="glossary-column">
        {% for block in column_1.split('\\n\\n') %}
        {% set lines = block.split('\\n') %}
        <div class="glossary-block"><div class="glossary-title">{{ lines[0] }}</div><div class="glossary-body">{{ lines[1:] | join(' ') }}</div></div>
        {% endfor %}
      </div>
      <div class="glossary-column">
        {% for block in column_2.split('\\n\\n') %}
        {% set lines = block.split('\\n') %}
        <div class="glossary-block"><div class="glossary-title">{{ lines[0] }}</div><div class="glossary-body">{{ lines[1:] | join(' ') }}</div></div>
        {% endfor %}
      </div>
      <div class="glossary-column glossary-column-short">
        {% for block in column_3.split('\\n\\n') %}
        {% set lines = block.split('\\n') %}
        <div class="glossary-block"><div class="glossary-title">{{ lines[0] }}</div><div class="glossary-body">{{ lines[1:] | join(' ') }}</div></div>
        {% endfor %}
      </div>
    </div>
  </div>
</div>
</body>
</html>
""")
    write_text(template_dir / "styles.css", COMMON_HEADER_CSS + """
.columns { display: grid; grid-template-columns: 1fr 1fr .9fr; gap: 12mm; margin-top: 7mm; }
.glossary-column { display: flex; flex-direction: column; gap: 6mm; }
.glossary-block { break-inside: avoid; }
.glossary-title { font-size: 5mm; font-weight: 700; margin-bottom: 1.3mm; }
.glossary-body { font-size: 3mm; line-height: 1.28; }
""")


def main() -> None:
    build_page_6()
    build_page_8()
    build_page_10()
    build_page_11()
    build_page_28()
    build_page_29()
    print("generated pages 6, 8, 10, 11, 28, 29")


if __name__ == "__main__":
    main()
