# Archive 目录说明

此目录存放**非核心但有用**的文件，包括：
- 测试脚本
- 参考文档
- 示例代码
- 旧版本备份

## 文件列表

### 📄 文档类
- `HTML模板需求.md` - 模板需求规格说明
- `文件结构示例.txt` - 项目结构说明

### 🔧 工具类
- `create_sample_excel.py` - 创建示例Excel数据（用于测试）
- `test_template.py` - 模板渲染测试脚本
- `代码示例.py` - 数据处理和模板渲染示例

### 📊 输出类
- `20250503_001_teams.html` - 生成的HTML示例
- `20250503_001_teams.pdf` - 生成的PDF示例

## 使用方法

需要使用时：
```bash
# 从archive复制到主目录
cp archive/test_template.py .
python3 test_template.py

# 使用完成后移回
mv test_template.py archive/
```

## 注意事项

⚠️ **这些文件不是运行必需的**
- 核心功能在 `templates/teams/` 目录中
- 此目录仅用于参考和测试

📅 **最后整理**: 2025-05-08
