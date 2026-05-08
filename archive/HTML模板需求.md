# HTML模板需求文档

## 概述
本模板用于生成InStat足球比赛统计报告的PDF文档。

## 模板类型
- **teams**: 球队数据报告（每支球队一行，包含汇总统计指标）
- **players**: 球员数据报告（每行一名球员，包含个人指标）

## 数据格式
### 球队数据 (team.xlsx)
- 列名前缀: `home_` (主队), `away_` (客队)
- 示例: `home_team`, `away_team`, `home_instat_index`, `away_shots_on_target`
- 每支球队一行数据

### 球员数据 (players.xlsx)
- 列名前缀: `home_` (主队球员), `away_` (客队球员)
- 每名球员一行数据
- 包含个人统计数据

## 输出文件
- HTML: `{match_id}_teams.html`
- PDF: `{match_id}_teams.pdf`

## 使用方法
```bash
python3 templates/teams/generate.py <match_id>
```

## 样式特点
- A4横向布局 (297mm x 210mm)
- 四列网格布局
- InStat品牌栏（绿色logo）
- 动态列名适配（无需手动映射）

---
*创建时间: 2025-05-08*
*最后更新: 2025-05-08*
