#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查看生成的提示词模板图片
"""

import os
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

def view_generated_images(img_dir='img', max_display=5):
    """查看生成的图片"""
    
    # 获取所有png文件
    img_files = [f for f in os.listdir(img_dir) if f.endswith('.png')]
    img_files.sort()
    
    print(f"找到 {len(img_files)} 张图片")
    
    # 显示前几张作为示例
    num_to_show = min(max_display, len(img_files))
    
    if num_to_show > 0:
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        axes = axes.flatten()
        
        for i in range(min(6, num_to_show)):
            img_path = os.path.join(img_dir, img_files[i])
            img = mpimg.imread(img_path)
            
            axes[i].imshow(img)
            axes[i].set_title(f"{img_files[i]}", fontsize=10)
            axes[i].axis('off')
        
        # 隐藏多余的子图
        for i in range(num_to_show, 6):
            axes[i].axis('off')
        
        plt.tight_layout()
        plt.savefig('preview.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("预览图已保存为 preview.png")
    
    # 打印所有文件列表
    print("\n生成的所有图片文件:")
    for i, filename in enumerate(img_files, 1):
        filepath = os.path.join(img_dir, filename)
        size = os.path.getsize(filepath) / 1024  # KB
        print(f"{i:2d}. {filename} ({size:.1f} KB)")

def get_image_info(img_dir='img'):
    """获取图片详细信息"""
    img_files = [f for f in os.listdir(img_dir) if f.endswith('.png')]
    img_files.sort()
    
    print("\n图片详细信息:")
    print("-" * 60)
    print(f"{'序号':<4} {'文件名':<20} {'尺寸':<12} {'大小':<10}")
    print("-" * 60)
    
    for i, filename in enumerate(img_files, 1):
        filepath = os.path.join(img_dir, filename)
        size = os.path.getsize(filepath) / 1024  # KB
        
        try:
            with Image.open(filepath) as img:
                dimensions = f"{img.width}x{img.height}"
        except:
            dimensions = "未知"
        
        print(f"{i:<4} {filename:<20} {dimensions:<12} {size:<6.1f}KB")

if __name__ == "__main__":
    print("提示词模板图片查看器")
    print("=" * 50)
    
    # 查看图片
    view_generated_images()
    
    # 获取详细信息
    get_image_info() 