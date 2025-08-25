#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提示词模板图片生成器
生成论文附录用的美观提示词模板图片
"""

import re
import os
import argparse
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import textwrap
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib import font_manager
import numpy as np

# 设置字体，强制使用英文字体，避免中文乱码
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Liberation Sans']
plt.rcParams['axes.unicode_minus'] = False
# 设置字体编码
plt.rcParams['font.family'] = ['sans-serif']

# 紫色主题配色
COLORS = {
    'title_bg': '#6B46C1',      # 标题背景深紫色
    'title_text': '#FFFFFF',    # 标题文字白色
    'content_bg': '#E5E7EB',    # 内容背景浅灰色（更好的对比度）
    'content_text': '#1F2937',  # 内容文字深灰色
    'border': '#8B5CF6',        # 边框紫色
    'desc_bg': '#F3F4F6'        # 描述背景浅灰色
}

class PromptImageGenerator:
    def __init__(self, output_dir='img'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 英文标题映射（只保留英文，避免乱码）
        self.title_map = {
            "超声图像扩充提示词": "Ultrasound Image Augmentation Prompt",
            "问答对生成提示词": "Q&A Generation Prompt", 
            "基础超声影像分析": "Basic Ultrasound Analysis",
            "详细超声报告模板": "Detailed Ultrasound Report Template",
            "结构化超声评估模板": "Structured Ultrasound Assessment",
            "提示词精炼模板": "Prompt Refinement Template",
            "提示词转换模板": "Prompt Transformation Template",
            "数据集任务描述模板": "Dataset Task Description Template",
            "英文提示词生成": "English Prompt Generation",
            "中文提示词生成": "Chinese Prompt Generation",
            "问答对优化模板": "Q&A Optimization Template",
            "医学影像分析系统角色": "Medical Imaging Analysis System Role",
            "图像分析任务模板": "Image Analysis Task Template",
            "一致性检查模板": "Consistency Check Template",
            "深度进化基础模板": "Depth Evolution Base Template",
            "广度进化模板": "Breadth Evolution Template",
            "多轮推理系统提示词": "Multi-round Reasoning System Prompt",
            "问题生成模板": "Question Generation Template",
            "胎儿超声平面分类": "Fetal Ultrasound Plane Classification",
            "病变位置检测": "Lesion Location Detection",
            "医学影像报告生成": "Medical Imaging Report Generation",
            "心脏功能测量评估": "Cardiac Function Assessment"
        }
        
    def parse_markdown_file(self, file_path):
        """解析markdown文件，提取提示词模板"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Markdown文件不存在: {file_path}")
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        templates = []
        
        # 匹配所有模板：### 或 #### 开头的标题 + 双重描述 + 代码块
        # 匹配格式：### x.x 标题 或 #### x.x.x 标题 + 双重描述 + 代码块
        template_pattern = r'(?:###|####)\s+([\d.]+)\s+([^\n]+)\n\n\*\*模板描述\*\*：([^\n]+)\n\*\*Template Description\*\*:\s*([^\n]+)\n\n```\n(.*?)\n```'
        matches = re.findall(template_pattern, content, re.DOTALL)
        
        print(f"Found {len(matches)} templates with pattern matching")
        
        for i, (section_num, title, chinese_desc, english_desc, template_content) in enumerate(matches, 1):
            # 转换标题为英文，除了中文提示词生成模板
            is_chinese_template = '中文提示词生成' in title
            
            if is_chinese_template:
                # 中文模板保留中文标题，但确保其他部分用英文
                eng_title = title.strip()
                final_desc = "Template for calling models to generate Chinese prompts"
            else:
                # 其他模板转换为英文
                eng_title = self.title_map.get(title.strip(), title.strip())
                final_desc = english_desc.strip()
            
            templates.append({
                'id': section_num,
                'title': eng_title,
                'description': final_desc,
                'content': template_content.strip(),
                'is_chinese': is_chinese_template
            })
            
            print(f"  Template {i}: {section_num} - {title.strip()}")
        
        # 处理独立的描述+代码块模板（如2.5.2节的特殊情况）
        standalone_pattern = r'\*\*模板描述\*\*：([^\n]+)\n\*\*Template Description\*\*:\s*([^\n]+)\n\n```\n(.*?)\n```'
        standalone_matches = re.findall(standalone_pattern, content, re.DOTALL)
        
        # 过滤掉已经被主要模式匹配的部分
        existing_contents = {t['content'] for t in templates}
        standalone_titles = [
            "Mathematical Reasoning Generation", 
            "Logical Reasoning Generation", 
            "Common Sense Reasoning Generation"
        ]
        
        j = 0
        for match in standalone_matches:
            chinese_desc, english_desc, prompt_content = match
            content_stripped = prompt_content.strip()
            
            if content_stripped not in existing_contents and j < len(standalone_titles):
                title = standalone_titles[j]
                templates.append({
                    'id': f'2.5.2-{j+1}',
                    'title': title,
                    'description': english_desc.strip(),
                    'content': content_stripped,
                    'is_chinese': False
                })
                print(f"  Standalone template: 2.5.2-{j+1} - {title}")
                j += 1
        
        print(f"Total templates found: {len(templates)}")
        return templates
    
    def calculate_optimal_layout(self, content, description=""):
        """根据内容长度动态计算最优布局"""
        max_chars_per_line = 120
        lines = []
        for paragraph in content.strip().split('\n'):
            if paragraph.strip():
                wrapped_lines = textwrap.fill(paragraph, width=max_chars_per_line).split('\n')
                lines.extend(wrapped_lines)
            else:
                lines.append('')
        content_length = len(lines)
        
        if content_length < 4:
            fig_width, fig_height = 11, 3
        else:
            fig_width, fig_height = 11, content_length / 3 + 2
        
        title_height = 0.9
        desc_height = 0.5 if description else 0
        content_font_size = 12
        desc_font_size = 13
        
        return {
            'fig_size': (fig_width, fig_height),
            'title_height': title_height,
            'desc_height': desc_height,
            'content_font_size': content_font_size,
            'desc_font_size': desc_font_size
        }
    
    def create_template_image(self, template, index):
        """为单个模板创建图片"""
        # 动态计算布局
        layout = self.calculate_optimal_layout(template['content'], template['description'])
        
        fig_width, fig_height = layout['fig_size']
        dpi = 300
        
        fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=dpi)
        ax.set_xlim(0, fig_width)
        ax.set_ylim(0, fig_height)
        ax.axis('off')
        
        # 设置边距和圆角
        margin = 0.1  # 减小边距，让内容占据更多空间
        
        # 绘制主体边框（圆角矩形）
        main_rect = patches.FancyBboxPatch(
            (margin, margin), 
            fig_width - 2*margin, 
            fig_height - 2*margin,
            boxstyle=f"round,pad=0.08",
            facecolor='white',
            edgecolor=COLORS['border'],
            linewidth=3
        )
        ax.add_patch(main_rect)
        
        # 动态布局高度
        title_height = layout['title_height']
        desc_height = layout['desc_height']
        
        # 绘制标题背景（圆角）
        title_rect = patches.FancyBboxPatch(
            (margin + 0.05, fig_height - margin - title_height - 0.05), 
            fig_width - 2*margin - 0.1, 
            title_height,
            boxstyle=f"round,pad=0.05",
            facecolor=COLORS['title_bg'],
            edgecolor='none'
        )
        ax.add_patch(title_rect)
        
        # 绘制描述背景（如果有描述）
        desc_y_start = fig_height - margin - title_height - 0.1
        if template['description'] and desc_height > 0:
            desc_rect = patches.FancyBboxPatch(
                (margin + 0.05, desc_y_start - desc_height + 0.015), 
                fig_width - 2*margin - 0.1, 
                desc_height - 0.10,
                boxstyle=f"round,pad=0.03",
                facecolor=COLORS['desc_bg'],
                edgecolor='none',
                alpha=0.8
            )
            ax.add_patch(desc_rect)
        
        # 计算内容区域 - 让content占据大部分空间
        content_y_start = (desc_y_start - desc_height - 0.05) if (template['description'] and desc_height > 0) else (desc_y_start - 0.05)
        content_height = content_y_start - margin - 0.15  # 增大内容区域高度
        
        content_rect = patches.FancyBboxPatch(
            (margin + 0.05, margin + 0.1), 
            fig_width - 2*margin - 0.1, 
            content_height,
            boxstyle=f"round,pad=0.05",
            facecolor=COLORS['content_bg'],
            edgecolor='none',
            alpha=0.9
        )
        ax.add_patch(content_rect)
        
        # 添加标题文字（格式：1.1 English Title）
        if template.get('is_chinese', False):
            # 中文模板保留中文，但为了避免乱码，显示英文版本
            title_text = f"{template['id']} Chinese Prompt Generation"
        else:
            title_text = f"{template['id']} {template['title']}"
        # 确保标题只包含ASCII字符
        title_text = ''.join(char for char in title_text if ord(char) < 128)
        
        ax.text(5, fig_height - margin - title_height/2 - 0.05, title_text, 
                ha='center', va='center', 
                fontsize=16, fontweight='bold', 
                color=COLORS['title_text'])
        
        # 添加描述文字（如果有）- 加大字体
        if template['description'] and desc_height > 0:
            # 格式化描述文字为"Template Description: ..."
            desc_text = f"{template['description']}"
            # 移除描述中的中文字符
            desc_text = ''.join(char for char in desc_text if ord(char) < 128 or char.isspace())
            if desc_text.strip():
                desc_wrapped = textwrap.fill(desc_text, width=100)
                ax.text(5, desc_y_start - desc_height/2, desc_wrapped,
                        ha='center', va='center',
                        fontsize=layout['desc_font_size'], style='italic',
                        color=COLORS['content_text'])
        
        # 处理内容文字 - 充分利用空间，加大字体
        content = template['content']
        
        # 移除content中的非ASCII字符，保留换行和基本符号
        clean_content = ''
        for char in content:
            if ord(char) < 128:
                clean_content += char
            else:
                clean_content += '?'  # 用?替换无法显示的字符
        clean_content = clean_content.strip()
        
        # 分割文字为多行，使用更大的行宽
        max_chars_per_line = 120
        lines = []
        for paragraph in clean_content.split('\n'):
            if paragraph.strip():
                wrapped_lines = textwrap.fill(paragraph, width=max_chars_per_line).split('\n')
                lines.extend(wrapped_lines)
            else:
                lines.append('')
        
        # 计算可用行数 - 最大化利用空间
        available_height = content_height - 0.2
        line_height = 0.3  # 减小行间距，容纳更多内容
        max_lines = int(available_height / line_height)
        
        if len(lines) > max_lines:
            lines = lines[:max_lines-1]
            lines.append("...")
        
        # 添加内容文字 - 充分利用整个内容区域，加大字体
        content_text_y_start = content_y_start - 0.15
        
        for i, line in enumerate(lines):
            y_pos = content_text_y_start - i * line_height
            if y_pos < margin + 0.2:  # 确保不超出边界
                break
            ax.text(margin + 0.25, y_pos, line, 
                    ha='left', va='top', 
                    fontsize=layout['content_font_size'], 
                    color=COLORS['content_text'],
                    wrap=True)
        
        # 保存图片
        plt.tight_layout()
        plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
        
        filename = f"{index:02d}_{template['id'].replace('.', '_')}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=dpi, bbox_inches='tight', 
                   facecolor='white', edgecolor='none', pad_inches=0.03)
        plt.close()
        
        print(f"Generated image: {filename} (size: {fig_width}x{fig_height})")
        return filepath
    
    def generate_all_images(self, markdown_file):
        """生成所有模板的图片"""
        templates = self.parse_markdown_file(markdown_file)
        
        print(f"Found {len(templates)} prompt templates")
        
        generated_files = []
        for i, template in enumerate(templates, 1):
            filepath = self.create_template_image(template, i)
            generated_files.append(filepath)
        
        return generated_files

def get_output_dir(markdown_file):
    """根据markdown文件名生成输出目录"""
    md_name = Path(markdown_file).stem
    return f"img/{md_name}"

def main():
    parser = argparse.ArgumentParser(
        description='提示词模板图片生成器 - 从Markdown文件生成美观的提示词模板图片',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python generate_prompt_images.py                                    # 使用默认文件
  python generate_prompt_images.py -f docs/my_templates.md           # 指定markdown文件
  python generate_prompt_images.py -f docs/my_templates.md -o custom_output/  # 指定输出目录
        """
    )
    
    parser.add_argument(
        '-f', '--file', 
        type=str, 
        default='docs/论文附录_提示词模板集合.md',
        help='指定要处理的markdown文件路径 (默认: docs/论文附录_提示词模板集合.md)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='指定输出目录 (默认: img/[markdown文件名])'
    )
    
    parser.add_argument(
        '--list-docs',
        action='store_true',
        help='列出docs目录下的所有markdown文件'
    )
    
    args = parser.parse_args()
    
    # 列出可用的markdown文件
    if args.list_docs:
        docs_dir = Path('docs')
        if docs_dir.exists():
            print("可用的markdown文件:")
            md_files = list(docs_dir.glob('*.md'))
            if md_files:
                for i, md_file in enumerate(md_files, 1):
                    print(f"  {i}. {md_file}")
            else:
                print("  未找到markdown文件")
        else:
            print("docs目录不存在")
        return
    
    # 检查输入文件是否存在
    if not os.path.exists(args.file):
        print(f"错误: 文件不存在 '{args.file}'")
        print("使用 --list-docs 查看可用的markdown文件")
        sys.exit(1)
    
    # 确定输出目录
    output_dir = args.output if args.output else get_output_dir(args.file)
    
    print(f"输入文件: {args.file}")
    print(f"输出目录: {output_dir}")
    print("-" * 50)
    
    # 生成图片
    generator = PromptImageGenerator(output_dir)
    try:
        generated_files = generator.generate_all_images(args.file)
        
        print(f"\n✅ 成功生成 {len(generated_files)} 张图片")
        print(f"📁 输出目录: {output_dir}")
        print("\n生成的文件:")
        for file in generated_files:
            print(f"  - {file}")
            
    except Exception as e:
        print(f"❌ 生成失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()