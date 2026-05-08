"""
示例代码 - 数据处理和模板渲染
此文件存放在 archive/ 目录中，需要时可以参考使用
"""

import pandas as pd
from jinja2 import Environment, FileSystemLoader


def example_data_processing():
    """示例：如何处理Excel数据"""
    
    # 读取Excel文件
    df = pd.read_excel("data/20250503_001_team.xlsx")
    
    # 动态提取主队数据
    home_stats = {}
    for col in df.columns:
        if col.startswith("home_"):
            field_name = col[5:]  # 去掉 "home_" 前缀
            value = df.iloc[0].get(col, "")
            home_stats[field_name] = str(value) if pd.notna(value) else ""
    
    return home_stats


def example_template_rendering():
    """示例：如何渲染Jinja2模板"""
    
    template_dir = "templates/teams"
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("stats.html")
    
    data = {
        "team_home": "TOTTENHAM",
        "team_away": "ARSENAL",
        "score_home": 2,
        "score_away": 0,
        "home_stats": {"instat_index": "307"},
        "away_stats": {"instat_index": "282"},
    }
    
    html_content = template.render(**data)
    return html_content


if __name__ == "__main__":
    print("这是一个示例代码文件")
    print("实际运行时请从 archive/ 目录移出使用")
