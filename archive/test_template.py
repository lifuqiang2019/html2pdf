"""
模板测试脚本
用于测试HTML渲染和样式效果
"""

import os
from jinja2 import Environment, FileSystemLoader


def test_template_rendering():
    """测试模板渲染功能"""
    
    print("=" * 60)
    print("模板测试脚本")
    print("=" * 60)
    
    template_dir = "templates/teams"
    
    if not os.path.exists(template_dir):
        print(f"❌ 错误: 模板目录不存在: {template_dir}")
        return False
    
    try:
        env = Environment(loader=FileSystemLoader(template_dir))
        template = env.get_template("stats.html")
        
        # 测试数据
        test_data = {
            "match_name": "TEST MATCH",
            "team_home": "HOME TEAM",
            "team_away": "AWAY TEAM",
            "score_home": 3,
            "score_away": 1,
            "page_number": 3,
            
            "home_stats": {
                "name": "HOME TEAM",
                "instat_index": "300",
                "instat_index_1h": "150",
                "instat_index_2h": "150",
                "shots_on_target": "8/4",
                "ball_possession": "55%",
                # ... 更多字段
            },
            
            "away_stats": {
                "name": "AWAY TEAM",
                "instat_index": "250",
                "instat_index_1h": "120",
                "instat_index_2h": "130",
                "shots_on_target": "6/2",
                "ball_possession": "45%",
                # ... 更多字段
            },
            
            # SVG占位符
            "header_brand_svg": "",
            "instat_index_timeline_svg": '<div class="svg-placeholder">测试图表</div>',
            "shots_timeline_svg": "",
            "possession_timeline_svg": "",
            "possession_zones_svg": "",
            "ball_in_zones_svg": "",
            "challenges_zones_svg": "",
            "attacks_flanks_home_svg": "",
            "attacks_flanks_away_svg": "",
            "attacks_flanks_svg": "",
        }
        
        html_content = template.render(**test_data)
        
        output_path = "output/test_render.html"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        print(f"✓ 模板渲染成功！")
        print(f"✓ 输出文件: {output_path}")
        print(f"✓ HTML大小: {len(html_content)} 字节")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False


def check_template_files():
    """检查模板文件完整性"""
    
    print("\n检查模板文件...")
    
    required_files = [
        "templates/teams/generate.py",
        "templates/teams/stats.html",
        "templates/teams/styles.css",
    ]
    
    all_exist = True
    
    for filepath in required_files:
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"  ✓ {filepath} ({size:,} bytes)")
        else:
            print(f"  ❌ {filepath} (缺失)")
            all_exist = False
    
    return all_exist


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("InStat PDF 模板测试工具")
    print("=" * 60 + "\n")
    
    files_ok = check_template_files()
    
    if files_ok:
        success = test_template_rendering()
        
        if success:
            print("\n" + "=" * 60)
            print("✓ 所有测试通过！")
            print("=" * 60 + "\n")
        else:
            print("\n" + "=" * 60)
            print("✗ 测试失败，请检查错误信息")
            print("=" * 60 + "\n")
    else:
        print("\n⚠ 缺少必要文件，请先创建完整的模板\n")
