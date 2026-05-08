"""
InStat PDF 模板编辑器 - Web应用主服务器
提供模板分类入口、在线配置、实时预览、PDF导出功能
"""

import os
import sys
import json
import time
import base64
import mimetypes
import html as html_lib
from flask import Flask, render_template, request, jsonify, send_file
from jinja2 import Environment, FileSystemLoader
from werkzeug.utils import secure_filename

# 初始化Flask应用
app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

# 获取项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
UPLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')

VISUAL_ASSET_SPECS = {
    'instat_index_timeline_svg': {'label': 'InStat Index Chart'},
    'shots_timeline_svg': {'label': 'Shots Chart'},
    'possession_timeline_svg': {'label': 'Possession Chart'},
    'ball_in_zones_svg': {'label': 'Ball In Zones Chart'},
    'challenges_zones_svg': {'label': 'Challenges Zones Chart'},
    'attacks_flanks_home_svg': {'label': 'Home Attacks Chart'},
    'attacks_flanks_away_svg': {'label': 'Away Attacks Chart'},
}

ALLOWED_UPLOAD_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'}


def load_template_config(template_dir):
    """读取模板配置"""

    config_file = os.path.join(template_dir, 'config.json')
    if not os.path.exists(config_file):
        return {'template_id': os.path.basename(template_dir), 'sections': []}

    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_template_image_fields(config):
    """收集模板中声明的图片字段"""

    image_fields = dict(VISUAL_ASSET_SPECS)

    for section in config.get('sections', []):
        for field in section.get('fields', []):
            if field.get('type') == 'image':
                image_fields[field['key']] = {
                    'label': field.get('label', field['key'])
                }

    return image_fields


def infer_default_match_id(template_dir):
    """从模板数据目录推断默认比赛ID"""

    data_dir = os.path.join(template_dir, 'data')
    if not os.path.exists(data_dir):
        return ''

    excel_files = sorted(f for f in os.listdir(data_dir) if f.endswith('.xlsx'))
    if not excel_files:
        return ''

    filename = excel_files[0]
    return filename[:-10] if filename.endswith('_team.xlsx') else os.path.splitext(filename)[0]


def file_to_data_url(file_path):
    """将本地文件转换为data URL，便于预览与导出共用"""

    mime_type, _ = mimetypes.guess_type(file_path)
    mime_type = mime_type or 'application/octet-stream'

    with open(file_path, 'rb') as f:
        encoded = base64.b64encode(f.read()).decode('ascii')

    return f'data:{mime_type};base64,{encoded}'


def build_visual_placeholder(label):
    safe_label = html_lib.escape(label)
    return (
        '<div class="visual-asset visual-asset-placeholder">'
        f'<span>{safe_label}</span>'
        '</div>'
    )


def build_visual_image_markup(source, label):
    safe_source = html_lib.escape(source, quote=True)
    safe_label = html_lib.escape(label)
    return (
        '<div class="visual-asset visual-asset-image">'
        f'<img src="{safe_source}" alt="{safe_label}">'
        '</div>'
    )


def resolve_export_asset_source(source):
    """导出 PDF 时将 /static/... 资源转换为可离线访问的 data URL"""

    if not source:
        return source

    source = str(source).strip()
    if not source.startswith('/static/'):
        return source

    static_relative_path = source[len('/static/'):]
    static_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', static_relative_path)

    if os.path.exists(static_file_path):
        return file_to_data_url(static_file_path)

    return source


def prepare_export_data(data):
    """复制导出数据并转换静态资源路径，避免 file:// 导出时图片失效"""

    prepared = dict(data)
    for key, value in list(prepared.items()):
        if key.endswith('_data'):
            continue
        if isinstance(value, str):
            prepared[key] = resolve_export_asset_source(value)
    return prepared


def resolve_visual_markup(data, field_key, label, fallback_content=''):
    """将上传图片、默认SVG和占位图统一转换为模板可渲染的HTML"""

    data_url = data.get(f'{field_key}_data', '')
    direct_value = data.get(field_key, '')
    source = data_url or direct_value

    if source:
        source = str(source).strip()
        if source.startswith('<'):
            return source
        return build_visual_image_markup(source, label)

    if fallback_content:
        fallback_content = str(fallback_content).strip()
        if fallback_content.startswith('<'):
            return fallback_content
        return build_visual_image_markup(fallback_content, label)

    return build_visual_placeholder(label)


def build_render_visual_assets(template_dir, data, config=None):
    """构建模板渲染所需的图片区块"""

    config = config or load_template_config(template_dir)
    image_fields = get_template_image_fields(config)
    match_id = data.get('match_id') or infer_default_match_id(template_dir)
    svg_dir = os.path.join(template_dir, 'data', 'svg')
    default_svgs = load_svgs(svg_dir, match_id)

    resolved = {}
    for field_key, spec in image_fields.items():
        resolved[field_key] = resolve_visual_markup(
            data,
            field_key,
            spec['label'],
            default_svgs.get(field_key, '')
        )

    return resolved


@app.route('/')
def index():
    """模板分类入口页面"""
    
    # 扫描所有可用模板包
    templates = []
    
    if os.path.exists(TEMPLATES_DIR):
        for item in sorted(os.listdir(TEMPLATES_DIR)):
            template_path = os.path.join(TEMPLATES_DIR, item)
            
            # 只处理目录（每个目录是一个模板包）
            if os.path.isdir(template_path) and not item.startswith('__'):
                config_file = os.path.join(template_path, 'config.json')
                
                if os.path.exists(config_file):
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                    
                    templates.append({
                        'id': item,
                        'name': config.get('template_name', item),
                        'description': config.get('description', ''),
                        'status': config.get('status', 'active'),
                        'path': f'/{item}'
                    })
                else:
                    templates.append({
                        'id': item,
                        'name': item.replace('_', ' ').title(),
                        'description': f'{item} 模板',
                        'status': 'active',
                        'path': f'/{item}'
                    })
    
    return render_template('index.html', templates=templates)


@app.route('/<template_id>')
def template_editor(template_id):
    """模板编辑器页面"""
    
    template_dir = os.path.join(TEMPLATES_DIR, template_id)
    
    if not os.path.exists(template_dir):
        return "模板不存在", 404
    
    # 加载模板配置
    config_file = os.path.join(template_dir, 'config.json')
    config = load_template_config(template_dir)
    
    # 加载默认数据（从Excel或示例数据）
    default_data = load_default_data(template_dir, template_id)
    
    return render_template('editor.html', 
                         template_id=template_id,
                         config=config, 
                         default_data=json.dumps(default_data, ensure_ascii=False))


def load_default_data(template_dir, template_id):
    """加载模板的默认数据"""
    
    import pandas as pd
    
    data_dir = os.path.join(template_dir, 'data')
    config = load_template_config(template_dir)
    image_fields = get_template_image_fields(config)
    default_data = {
        'match_id': infer_default_match_id(template_dir) or template_id,
        'match_name': '',
        'team_home': '',
        'team_away': '',
        'score_home': 0,
        'score_away': 0,
        'page_number': 3,
        'home_stats': {},
        'away_stats': {},
    }

    for field_key in image_fields:
        default_data[field_key] = ''
        default_data[f'{field_key}_data'] = ''

    default_data_file = os.path.join(template_dir, 'default_data.json')
    if os.path.exists(default_data_file):
        with open(default_data_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        default_data.update(loaded_data)
        default_data['home_stats'] = loaded_data.get('home_stats', default_data.get('home_stats', {}))
        default_data['away_stats'] = loaded_data.get('away_stats', default_data.get('away_stats', {}))
        return default_data
    
    # 尝试从Excel加载数据
    try:
        if not os.path.exists(data_dir):
            return default_data
        excel_files = [f for f in os.listdir(data_dir) if f.endswith('.xlsx')]
        if excel_files:
            excel_path = os.path.join(data_dir, excel_files[0])
            df = pd.read_excel(excel_path)
            
            # 提取基本信息
            default_data['match_name'] = str(df.iloc[0].get('match_name', ''))
            default_data['team_home'] = str(df.iloc[0].get('home_team', ''))
            default_data['team_away'] = str(df.iloc[0].get('away_team', ''))
            
            score_home = df.iloc[0].get('score_home')
            score_away = df.iloc[0].get('score_away')
            
            default_data['score_home'] = int(score_home) if pd.notna(score_home) else 0
            default_data['score_away'] = int(score_away) if pd.notna(score_away) else 0
            
            # 提取主队统计数据
            home_cols = [c for c in df.columns if c.startswith('home_')]
            for col in home_cols:
                key = col.replace('home_', '')
                value = df.iloc[0].get(col, '')
                default_data['home_stats'][key] = str(value) if pd.notna(value) else ''
            
            # 提取客队统计数据
            away_cols = [c for c in df.columns if c.startswith('away_')]
            for col in away_cols:
                key = col.replace('away_', '')
                value = df.iloc[0].get(col, '')
                default_data['away_stats'][key] = str(value) if pd.notna(value) else ''
                
    except Exception as e:
        print(f"WARNING: 加载默认数据失败: {e}")
    
    return default_data


@app.route('/api/upload/<template_id>/<field_key>', methods=['POST'])
def api_upload_asset(template_id, field_key):
    """API: 上传预览/导出所用图片资源"""

    try:
        template_dir = os.path.join(TEMPLATES_DIR, template_id)
        config = load_template_config(template_dir)
        image_fields = get_template_image_fields(config)

        if field_key not in image_fields:
            return jsonify({'success': False, 'error': '不支持的图片字段'}), 400

        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '未找到上传文件'}), 400

        file = request.files['file']
        if not file or not file.filename:
            return jsonify({'success': False, 'error': '文件名为空'}), 400

        extension = os.path.splitext(file.filename)[1].lower()
        if extension not in ALLOWED_UPLOAD_EXTENSIONS:
            return jsonify({'success': False, 'error': '仅支持 PNG/JPG/JPEG/GIF/WEBP/SVG'}), 400

        template_upload_dir = os.path.join(UPLOADS_DIR, secure_filename(template_id))
        os.makedirs(template_upload_dir, exist_ok=True)

        filename = f"{secure_filename(field_key)}_{int(time.time() * 1000)}{extension}"
        saved_path = os.path.join(template_upload_dir, filename)
        file.save(saved_path)

        return jsonify({
            'success': True,
            'url': f'/static/uploads/{secure_filename(template_id)}/{filename}',
            'data_url': file_to_data_url(saved_path),
            'filename': filename,
        })

    except Exception as e:
        print(f"ERROR: Upload error - {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/preview/<template_id>', methods=['POST'])
def api_preview(template_id):
    """API: 生成实时预览HTML"""
    
    try:
        data = request.json
        template_dir = os.path.join(TEMPLATES_DIR, template_id)
        config = load_template_config(template_dir)
        
        # 渲染HTML模板
        html_template = os.path.join(template_dir, 'stats.html')
        css_file = os.path.join(template_dir, 'styles.css')
        
        if not os.path.exists(html_template):
            return jsonify({'success': False, 'error': 'HTML模板不存在'}), 400
        
        env = Environment(loader=FileSystemLoader(template_dir))
        template = env.get_template('stats.html')
        
        # 读取CSS
        css_content = ''
        if os.path.exists(css_file):
            with open(css_file, 'r', encoding='utf-8') as f:
                css_content = f.read()
        
        render_data = {
            **data,
            'page_number': data.get('page_number', 3),
            'embedded_css': css_content,
            **build_render_visual_assets(template_dir, data, config),
        }
        
        html_content = template.render(**render_data)
        
        return jsonify({'success': True, 'html': html_content})
        
    except Exception as e:
        print(f"ERROR: Preview error - {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/export/pdf/<template_id>', methods=['POST'])
def api_export_pdf(template_id):
    """API: 导出PDF"""
    
    try:
        from playwright.sync_api import sync_playwright
        
        data = prepare_export_data(request.json or {})
        match_id = data.get('match_id') or infer_default_match_id(os.path.join(TEMPLATES_DIR, template_id))
        export_id = data.get('export_id') or f"{data.get('team_home', 'custom')}_{int(time.time() * 1000)}"
        
        template_dir = os.path.join(TEMPLATES_DIR, template_id)
        config = load_template_config(template_dir)
        output_dir = os.path.join(template_dir, 'output')
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成完整HTML（包含真实SVG）
        html_template = os.path.join(template_dir, 'stats.html')
        css_file = os.path.join(template_dir, 'styles.css')
        
        env = Environment(loader=FileSystemLoader(template_dir))
        template = env.get_template('stats.html')
        
        with open(css_file, 'r', encoding='utf-8') as f:
            css_content = f.read()
        
        render_data = {
            **data,
            'page_number': data.get('page_number', 3),
            'embedded_css': css_content,
            **build_render_visual_assets(template_dir, data, config),
        }
        
        html_content = template.render(**render_data)
        
        # 保存临时HTML
        temp_html = os.path.join(output_dir, f'temp_{export_id}.html')
        temp_pdf = os.path.join(output_dir, f'{export_id}_report.pdf')
        
        with open(temp_html, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # 使用Playwright生成PDF
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f'file://{os.path.abspath(temp_html)}')
            page.wait_for_timeout(1000)
            
            page.pdf(
                path=temp_pdf,
                format='A4',
                landscape=True,
                margin={'top': '0mm', 'bottom': '0mm', 'left': '0mm', 'right': '0mm'},
                print_background=True
            )
            browser.close()
        
        return send_file(temp_pdf, as_attachment=True, download_name=f'{export_id}_{template_id}.pdf')
        
    except Exception as e:
        print(f"ERROR: Export error - {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


def load_svgs(svg_dir, match_id):
    """加载SVG文件"""
    
    svg_data = {}
    
    if not os.path.exists(svg_dir):
        return svg_data
    
    svg_mappings = [
        ('instat_index_timeline_svg', ['instat_timeline.svg']),
        ('shots_timeline_svg', ['shots_timeline.svg']),
        ('possession_timeline_svg', ['possession_timeline.svg']),
        ('ball_in_zones_svg', ['ball_zones.svg', 'possession_zones.svg']),
        ('challenges_zones_svg', ['challenges_zones.svg']),
        ('attacks_flanks_home_svg', ['attacks_flanks_home.svg', 'attacks_home.svg']),
        ('attacks_flanks_away_svg', ['attacks_flanks_away.svg', 'attacks_away.svg']),
    ]
    
    for key, possible_names in svg_mappings:
        for name in possible_names:
            filepath = os.path.join(svg_dir, f"{match_id}_{name}") if match_id else os.path.join(svg_dir, name)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    svg_data[key] = f.read()
                break
        else:
            svg_data[key] = ''
    
    return svg_data


if __name__ == '__main__':
    print("=" * 60)
    print("InStat PDF Template Editor")
    print("=" * 60)
    print(f"Project root: {BASE_DIR}")
    print(f"Templates dir: {TEMPLATES_DIR}")
    print(f"Access: http://localhost:5001")
    print("=" * 60 + "\n")
    
    app.run(debug=False, port=5001, host='0.0.0.0', use_reloader=False)
