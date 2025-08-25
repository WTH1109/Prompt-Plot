# Prompt-Plot: 提示词模板图片生成器

一个专业的提示词模板可视化工具，用于从Markdown文档生成美观的提示词模板图片，特别适用于学术论文、技术文档和教学材料。

## 🌟 特性

- 📝 **Markdown解析**: 自动解析标准格式的Markdown文档，提取提示词模板
- 🎨 **美观设计**: 紫色主题的现代化UI设计，支持圆角边框和渐变效果
- 📐 **自适应布局**: 根据内容长度动态调整图片尺寸和布局
- 🗂️ **组织有序**: 支持按文档名称自动创建输出目录
- 🔧 **命令行工具**: 灵活的命令行界面，支持批量处理
- 🌍 **国际化支持**: 自动处理中英文混合内容，避免字体乱码

## 📁 项目结构

```
Prompt-Plot/
├── generate_prompt_images.py    # 主程序文件
├── view_images.py              # 图片查看工具
├── README.md                   # 项目文档
├── .gitignore                  # Git忽略文件
├── docs/                       # Markdown文档目录
│   ├── 论文附录_提示词模板集合.md
│   └── teaching.txt
├── data/                       # JSON数据文件目录
│   ├── prompt_templates_and_synthetic_data.json
│   ├── public_data_prompt_templates_and_synthetic_data.json
│   └── distillation_templete.json
├── img/                        # 生成的图片目录
│   └── [文档名]/               # 按文档名称组织的图片
└── output/                     # 备用输出目录
```

## 🚀 快速开始

### 环境要求

```bash
pip install matplotlib pillow numpy
```

### 基本使用

1. **使用默认文档生成图片**
   ```bash
   python generate_prompt_images.py
   ```

2. **指定Markdown文件**
   ```bash
   python generate_prompt_images.py -f docs/my_templates.md
   ```

3. **自定义输出目录**
   ```bash
   python generate_prompt_images.py -f docs/my_templates.md -o custom_output/
   ```

4. **查看可用的文档文件**
   ```bash
   python generate_prompt_images.py --list-docs
   ```

### 高级用法

**批量处理多个文档:**
```bash
# 处理docs目录下的所有markdown文件
for file in docs/*.md; do
    python generate_prompt_images.py -f "$file"
done
```

**查看生成的图片:**
```bash
python view_images.py img/论文附录_提示词模板集合/
```

## 📝 Markdown格式要求

你的Markdown文档应该遵循以下格式：

```markdown
### 1.1 模板标题

**模板描述**：中文描述内容
**Template Description**: English description content

```
模板内容写在这里
可以包含多行
支持参数占位符如 {parameter}
```

#### 2.1.1 子模板标题

**模板描述**：子模板的中文描述
**Template Description**: Sub-template English description

```
子模板的内容
```
```

### 支持的格式特性

- ✅ 三级标题 (`###`) 和四级标题 (`####`)
- ✅ 双语描述（中文 + 英文）
- ✅ 代码块包装的模板内容
- ✅ 自动编号系统（如 1.1, 2.1.1 等）
- ✅ 特殊字符和参数占位符

## 🎨 视觉设计

### 配色方案
- **标题背景**: 深紫色 (#6B46C1)
- **标题文字**: 白色 (#FFFFFF)
- **内容背景**: 浅灰色 (#E5E7EB)
- **内容文字**: 深灰色 (#1F2937)
- **边框颜色**: 紫色 (#8B5CF6)
- **描述背景**: 浅灰色 (#F3F4F6)

### 布局特性
- 🔘 圆角边框设计
- 📏 自适应内容尺寸
- 🎯 重点内容突出显示
- 📱 高分辨率输出 (300 DPI)

## 🛠️ 命令行参数

| 参数 | 简写 | 描述 | 默认值 |
|------|------|------|--------|
| `--file` | `-f` | 指定Markdown文件路径 | `docs/论文附录_提示词模板集合.md` |
| `--output` | `-o` | 指定输出目录 | `img/[文档名]` |
| `--list-docs` | - | 列出可用的Markdown文件 | - |

## 📊 输出说明

生成的图片具有以下特征：

- **文件命名**: `{序号}_{模板ID}.png` (如: `01_1_1.png`)
- **图片格式**: PNG格式，支持透明背景
- **分辨率**: 300 DPI高清输出
- **尺寸**: 根据内容自动调整，通常为11寸宽度
- **组织方式**: 按Markdown文件名自动创建子目录

## 🔧 自定义配置

### 修改配色主题

编辑 `generate_prompt_images.py` 中的 `COLORS` 字典：

```python
COLORS = {
    'title_bg': '#你的颜色',      # 标题背景色
    'title_text': '#你的颜色',    # 标题文字色
    'content_bg': '#你的颜色',    # 内容背景色
    'content_text': '#你的颜色',  # 内容文字色
    'border': '#你的颜色',        # 边框颜色
    'desc_bg': '#你的颜色'        # 描述背景色
}
```

### 调整布局参数

在 `calculate_optimal_layout` 方法中修改：

```python
# 调整图片尺寸
fig_width, fig_height = 12, content_length / 2.5 + 2

# 调整字体大小
content_font_size = 14
desc_font_size = 15
```

## 🐛 常见问题

### 1. 字体乱码问题
**问题**: 生成的图片中出现中文乱码
**解决**: 程序已自动配置英文字体，会将中文转换为英文或用占位符替代

### 2. 文件不存在错误
**问题**: `错误: 文件不存在 'xxx.md'`
**解决**: 
- 使用 `--list-docs` 查看可用文件
- 确保文件路径正确
- 检查文件是否在 `docs/` 目录下

### 3. 输出目录权限问题
**问题**: 无法创建输出目录
**解决**: 确保当前用户有写入权限，或使用 `-o` 指定可写的目录

### 4. 模板解析失败
**问题**: 未找到模板或模板数量不正确
**解决**: 
- 检查Markdown格式是否符合要求
- 确保有双语描述和代码块
- 查看控制台输出的调试信息

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 🐛 提交Issue: [GitHub Issues](https://github.com/your-username/Prompt-Plot/issues)
- 📧 邮箱: your-email@example.com

## 🙏 致谢

- [Matplotlib](https://matplotlib.org/) - 强大的Python绘图库
- [Pillow](https://python-pillow.org/) - Python图像处理库
- 感谢所有贡献者和用户的支持

---

⭐ 如果这个项目对你有帮助，请给我们一个星标！
