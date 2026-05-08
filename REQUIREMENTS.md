# InStat PDF Template Editor - 需求文档

## 1. 项目概述

本项目是一个基于 Flask 的 PDF 模板编辑器，用于生成足球比赛球队统计数据报告（InStat风格）。

## 2. 功能需求

### 2.1 核心功能

| 需求编号 | 功能名称 | 需求描述 | 优先级 |
| :--- | :--- | :--- | :--- |
| FR-001 | 模板编辑 | 用户可通过左侧表单编辑PDF模板的配置数据 | 高 |
| FR-002 | 实时预览 | 右侧实时显示PDF预览效果 | 高 |
| FR-003 | 刷新预览 | 点击刷新按钮更新右侧PDF预览，不跳转页面 | 高 |
| FR-004 | PDF导出 | 支持将编辑内容导出为PDF文件 | 高 |

### 2.2 页面布局

| 需求编号 | 布局名称 | 需求描述 | 优先级 |
| :--- | :--- | :--- | :--- |
| FR-005 | 四列布局 | 页面采用4列网格布局展示统计数据 | 高 |
| FR-006 | 列1 - 主统计 | 第1列展示 Main statistics + InStat Index 图表 | 高 |
| FR-007 | 列2 - 射门 | 第2列展示 Shots + Shots 时间线图表 | 高 |
| FR-008 | 列3 - 控球 | 第3列展示 Ball possession + 控球时间线 + Ball in Zones 图表 | 高 |
| FR-009 | 列4 - 其他 | 第4列展示 Challenges + Passes + Lost balls + Pressing | 高 |

### 2.3 样式要求

| 需求编号 | 样式名称 | 需求描述 | 优先级 |
| :--- | :--- | :--- | :--- |
| FR-010 | 去除AI风格 | 移除项目中AI风格的设计元素和不必要的图标 | 中 |
| FR-011 | 固定表头 | 顶部表头样式固定存在，无需logo占位 | 高 |
| FR-012 | 简洁UI | UI设计简洁专业，避免多余装饰 | 中 |

### 2.4 数据渲染

| 需求编号 | 功能名称 | 需求描述 | 优先级 |
| :--- | :--- | :--- | :--- |
| FR-013 | 动态表格 | 表格数据支持动态渲染，通过JSON配置定义字段 | 高 |
| FR-014 | 百分比列 | 支持显示百分比数据列 | 高 |
| FR-015 | 缩进样式 | 支持子项数据的缩进显示 | 高 |

## 3. 非功能需求

### 3.1 性能需求

| 需求编号 | 性能指标 | 需求描述 | 优先级 |
| :--- | :--- | :--- | :--- |
| NF-001 | 预览响应 | 预览更新响应时间 < 200ms | 中 |
| NF-002 | 导出速度 | PDF导出时间 < 500ms | 中 |

### 3.2 兼容性需求

| 需求编号 | 兼容项 | 需求描述 | 优先级 |
| :--- | :--- | :--- | :--- |
| NF-003 | 浏览器兼容 | 支持 Chrome、Firefox、Safari 主流浏览器 | 高 |
| NF-004 | 打印兼容 | PDF内容打印时保持格式正确 | 高 |

## 4. 技术架构

### 4.1 技术栈

| 分类 | 技术 | 版本 |
| :--- | :--- | :--- |
| 后端 | Python Flask | 2.x |
| 前端 | HTML/CSS/JavaScript | - |
| 模板引擎 | Jinja2 | - |
| PDF生成 | WeasyPrint | - |

### 4.2 文件结构

```
pdfToHtml/
├── web/
│   ├── app.py              # Flask应用主文件
│   └── templates/
│       └── editor.html     # 编辑器页面模板
├── templates/
│   └── teams/
│       ├── stats.html      # PDF内容模板
│       ├── styles.css      # PDF样式文件
│       └── config.json     # 字段配置文件
└── README.md
```

### 4.3 核心组件

| 组件 | 说明 |
| :--- | :--- |
| app.py | 提供API接口，处理预览和导出请求 |
| editor.html | 编辑器UI，包含表单和预览区域 |
| stats.html | PDF模板，使用Jinja2动态渲染数据 |
| config.json | 定义可配置字段的元数据 |

## 5. API接口

### 5.1 预览接口

| 属性 | 值 |
| :--- | :--- |
| 方法 | POST |
| 路径 | `/api/preview/{template_id}` |
| 描述 | 获取PDF预览HTML |

**请求体**:
```json
{
  "team_home": "主队名称",
  "team_away": "客队名称",
  "score_home": 2,
  "score_away": 1,
  "home_stats": {...},
  "away_stats": {...}
}
```

**响应体**:
```json
{
  "success": true,
  "html": "<html>...</html>"
}
```

### 5.2 导出接口

| 属性 | 值 |
| :--- | :--- |
| 方法 | POST |
| 路径 | `/api/export/pdf/{template_id}` |
| 描述 | 导出PDF文件 |

## 6. 数据字段

### 6.1 比赛信息字段

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| match_name | string | 比赛名称 |
| team_home | string | 主队名称 |
| team_away | string | 客队名称 |
| score_home | number | 主队得分 |
| score_away | number | 客队得分 |

### 6.2 统计数据字段

| 字段分类 | 包含字段 |
| :--- | :--- |
| Main statistics | instat_index, chances_converted, goalkeeper_saves, fouls, cards, offsides, corners |
| Shots | shots_on_target, shots_wide, blocked_shots, shots_from_box, xg |
| Ball possession | ball_possession, ball_possessions_count, entrances_opp_half |
| Challenges | challenges_won, defensive_challenges, attacking_challenges, dribbles, tackles |
| Passes | passes_accurate, key_passes, short_passes, medium_passes, long_passes |
| Lost balls | lost_balls_own_half, ball_recoveries_opp_half |
| Pressing | pressing_successful, high_pressing, low_pressing |

## 7. 配置说明

### 7.1 config.json 结构

```json
{
  "template_id": "teams",
  "template_name": "球队统计报告",
  "version": "1.0.0",
  "sections": [
    {
      "id": "match_info",
      "title": "比赛信息",
      "fields": [
        {"key": "match_name", "label": "比赛名称", "type": "text"}
      ]
    }
  ]
}
```

## 8. 运行环境

### 8.1 依赖安装

```bash
cd web
pip install -r requirements.txt
```

### 8.2 启动命令

```bash
cd web
python app.py
```

### 8.3 访问地址

- 开发环境: `http://localhost:5001`

---

**文档版本**: v1.0  
**创建日期**: 2026-05-08  
**适用项目**: InStat PDF Template Editor