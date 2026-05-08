"""
球队统计报告生成器
完整独立模板 - 包含HTML、CSS、数据处理的全部逻辑
"""

import os
import sys
import pandas as pd
from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright


def load_svg(svg_dir, filename):
    """读取SVG文件"""
    filepath = os.path.join(svg_dir, filename)
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def load_svg_with_fallback(svg_dir, *filenames):
    """按顺序读取多个候选SVG"""
    for filename in filenames:
        content = load_svg(svg_dir, filename)
        if content:
            return content
    return ""


def build_svg_placeholder(width=80, height=46, text="暂无图片"):
    """生成SVG占位符"""
    return f'''<div class="svg-placeholder no-data" style="width:{width}mm;height:{height}mm;">
    <span>{text}</span>
</div>'''


def build_attack_side_placeholder_svg(direction="left"):
    """生成Attacks占位符"""
    if direction == "right":
        arrow = """
  <line x1="22" y1="20" x2="58" y2="20" stroke="#ffffff" stroke-width="3"/>
  <polygon points="58,16 66,20 58,24" fill="#ffffff"/>
  <line x1="26" y1="35" x2="60" y2="35" stroke="#ffffff" stroke-width="2.5"/>
  <polygon points="60,31 67,35 60,39" fill="#ffffff"/>
  <line x1="30" y1="50" x2="56" y2="50" stroke="#ffffff" stroke-width="2"/>
  <polygon points="56,46 63,50 56,54" fill="#ffffff"/>"""
    else:
        arrow = """
  <line x1="62" y1="20" x2="26" y2="20" stroke="#ffffff" stroke-width="3"/>
  <polygon points="26,16 18,20 26,24" fill="#ffffff"/>
  <line x1="58" y1="35" x2="24" y2="35" stroke="#ffffff" stroke-width="2.5"/>
  <polygon points="24,31 17,35 24,39" fill="#ffffff"/>
  <line x1="54" y1="50" x2="28" y2="50" stroke="#ffffff" stroke-width="2"/>
  <polygon points="28,46 21,50 28,54" fill="#ffffff"/>"""
    
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="80" height="46" viewBox="0 0 80 46">
  <rect width="80" height="46" fill="#6b8e6b" rx="2"/>
  <rect x="2.5" y="2.5" width="75" height="41" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="1"/>
  <line x1="40" y1="2.5" x2="40" y2="43.5" stroke="rgba(255,255,255,0.55)" stroke-width="1"/>
  <circle cx="40" cy="23" r="8" fill="none" stroke="rgba(255,255,255,0.55)" stroke-width="1"/>
{arrow}
</svg>"""


def prepare_team_stats(df_team, is_home=True):
    """动态提取球队统计数据"""
    prefix = "home" if is_home else "away"
    team_name_col = f"{prefix}_team"
    team_name = df_team.iloc[0].get(team_name_col, "") if team_name_col in df_team.columns else ""
    
    stats = {"name": str(team_name)}
    
    for col in df_team.columns:
        if col.startswith(f"{prefix}_") and col != team_name_col:
            field_name = col[len(prefix) + 1:]
            value = df_team.iloc[0].get(col, "")
            stats[field_name] = str(value) if pd.notna(value) else ""
    
    return stats


def load_all_svgs(match_id, data_dir="./data"):
    """加载所有SVG图表"""
    svg_dir = os.path.join(data_dir, "svg")
    
    svg_data = {
        "header_brand_svg": load_svg_with_fallback(svg_dir, f"{match_id}_header_brand.svg", f"{match_id}_top_brand.svg"),
        "instat_index_timeline_svg": load_svg(svg_dir, f"{match_id}_instat_timeline.svg"),
        "shots_timeline_svg": load_svg(svg_dir, f"{match_id}_shots_timeline.svg"),
        "possession_timeline_svg": load_svg(svg_dir, f"{match_id}_possession_timeline.svg"),
        "possession_zones_svg": load_svg_with_fallback(svg_dir, f"{match_id}_possession_zones.svg", f"{match_id}_ball_zones.svg"),
        "ball_in_zones_svg": load_svg(svg_dir, f"{match_id}_ball_zones.svg"),
        "challenges_zones_svg": load_svg(svg_dir, f"{match_id}_challenges_zones.svg"),
        "attacks_flanks_home_svg": load_svg_with_fallback(svg_dir, f"{match_id}_attacks_flanks_home.svg", f"{match_id}_attacks_home.svg") or build_attack_side_placeholder_svg("right"),
        "attacks_flanks_away_svg": load_svg_with_fallback(svg_dir, f"{match_id}_attacks_flanks_away.svg", f"{match_id}_attacks_away.svg") or build_attack_side_placeholder_svg("left"),
        "attacks_flanks_svg": load_svg_with_fallback(svg_dir, f"{match_id}_attacks_flanks.svg", f"{match_id}_attacks_zones.svg"),
    }
    
    for key in svg_data:
        if not svg_data[key]:
            svg_data[key] = build_svg_placeholder(text=f"暂无{key.replace('_', ' ').title()}图表")
    
    return svg_data


def generate(match_id, data_dir=None, output_dir=None):
    """生成球队统计PDF报告
    
    参数:
        match_id: 比赛ID，例如 "20250503_001"
        data_dir: 数据目录路径（默认为模板目录下的data）
        output_dir: 输出目录路径（默认为模板目录下的output）
        
    返回:
        bool: 是否成功生成
    """
    
    # 获取脚本所在目录作为基准
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 设置默认路径（相对于脚本目录）
    if data_dir is None:
        data_dir = os.path.join(script_dir, "data")
    if output_dir is None:
        output_dir = os.path.join(script_dir, "output")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 读取数据
    team_excel = os.path.join(data_dir, f"{match_id}_team.xlsx")
    if not os.path.exists(team_excel):
        print(f"错误: 找不到文件 {team_excel}")
        return False
    
    print(f"找到数据文件: {team_excel}")
    df_team = pd.read_excel(team_excel)
    
    # 准备数据
    match_info = {
        "match_name": str(df_team.iloc[0].get("match_name", "")),
        "team_home": str(df_team.iloc[0].get("home_team", "")),
        "team_away": str(df_team.iloc[0].get("away_team", "")),
        "score_home": df_team.iloc[0].get("score_home", ""),
        "score_away": df_team.iloc[0].get("score_away", ""),
        "page_number": 3,
    }
    
    home_stats = prepare_team_stats(df_team, is_home=True)
    away_stats = prepare_team_stats(df_team, is_home=False)
    
    print(f"\n主队 ({home_stats.get('name', 'Unknown')}) 统计字段数: {len(home_stats)}")
    print(f"客队 ({away_stats.get('name', 'Unknown')}) 统计字段数: {len(away_stats)}")
    
    svg_data = load_all_svgs(match_id, data_dir)
    
    # 渲染HTML
    template_dir = os.path.dirname(os.path.abspath(__file__))
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("stats.html")
    
    # 读取并内嵌CSS样式
    css_path = os.path.join(template_dir, "styles.css")
    with open(css_path, "r", encoding="utf-8") as f:
        css_content = f.read()
    
    # 合并所有数据（包含CSS）
    render_data = {**match_info, "home_stats": home_stats, "away_stats": away_stats, **svg_data, "embedded_css": css_content}
    
    html_content = template.render(**render_data)
    
    html_path = os.path.join(output_dir, f"{match_id}_teams.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML已保存: {html_path}")
    
    # 生成PDF
    pdf_path = os.path.join(output_dir, f"{match_id}_teams.pdf")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            file_url = f"file://{os.path.abspath(html_path)}"
            page.goto(file_url)
            page.wait_for_timeout(1000)
            
            page.pdf(
                path=pdf_path,
                format="A4",
                landscape=True,
                margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"},
                print_background=True
            )
            browser.close()
        
        print(f"PDF生成完成: {pdf_path}")
        return True
        
    except Exception as e:
        print(f"PDF生成失败: {e}")
        return False


if __name__ == "__main__":
    match_id = sys.argv[1] if len(sys.argv) > 1 else "20250503_001"
    print(f"开始生成球队统计报告 (Match ID: {match_id})...")
    
    if generate(match_id):
        print("\n✓ 报告生成成功！")
    else:
        print("\n✗ 报告生成失败！")
        sys.exit(1)
